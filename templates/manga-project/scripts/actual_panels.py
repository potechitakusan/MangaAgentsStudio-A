"""採用PNGを見て測った枠を記録し、同じ版のコマを実寸で切り出す。"""
from __future__ import annotations

import argparse
import hashlib
from io import BytesIO
import json
import math
from pathlib import Path, PureWindowsPath

try:
    from PIL import Image, ImageChops, ImageDraw, ImageFont
except ImportError:
    raise SystemExit("実際のコマ位置の記録にはPillowが必要です。docs/SETUP.md を参照してください。")


def project_path(root: Path, value: str) -> Path:
    if not isinstance(value, str) or not value or PureWindowsPath(value).anchor or ":" in value:
        raise ValueError("作品ルートからの相対パスを指定してください")
    path = (root / value).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError(f"作品フォルダの外を参照しています: {value}")
    return path


def region_box(mask: Image.Image, region: list) -> tuple[int, int, int, int]:
    """コマの外接矩形内の比率を、切り出しと比較図で同じ画素範囲にする。"""
    if not isinstance(region, list) or len(region) != 4 or not all(
        type(v) in (int, float) and 0 <= v <= 1 for v in region
    ) or region[0] >= region[2] or region[1] >= region[3]:
        raise ValueError("region は左・上・右・下を0〜1の範囲で指定してください")
    x1, y1, x2, y2 = region
    box = (math.floor(x1 * mask.width), math.floor(y1 * mask.height),
           math.ceil(x2 * mask.width), math.ceil(y2 * mask.height))
    if not mask.crop(box).getbbox():
        raise ValueError("region がコマの外です")
    return box


def _polygon(panel: dict, size: tuple[int, int]) -> list:
    if "rect" in panel:
        rect = panel["rect"]
        if "polygon" in panel or not isinstance(rect, list) or len(rect) != 4 or not all(
            type(v) is int for v in rect
        ) or rect[0] >= rect[2] or rect[1] >= rect[3]:
            raise ValueError("矩形は rect だけで左・上・右・下を整数pxで指定してください")
        x1, y1, x2, y2 = rect
        points = [[x1, y1], [x2, y1], [x2, y2], [x1, y2]]
    else:
        points = panel.get("polygon")
    if not isinstance(points, list) or not 3 <= len(points) <= 256 or not all(
        isinstance(p, list) and len(p) == 2 and
        all(type(v) is int and 0 <= v <= limit for v, limit in zip(p, size)) for p in points
    ):
        raise ValueError("頂点はページ内の整数pxで3〜256点を順に指定してください")

    def side(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    edges = list(zip(points, points[1:] + points[:1]))
    for i, (a, b) in enumerate(edges):
        if a == b:
            raise ValueError("頂点が重複しています。最後に始点を繰り返す必要はありません")
        for j in range(i + 2, len(edges)):
            if i == 0 and j == len(edges) - 1:
                continue
            c, d = edges[j]
            if any(max(a[k], b[k]) < min(c[k], d[k]) or max(c[k], d[k]) < min(a[k], b[k])
                   for k in (0, 1)):
                continue
            if side(a, b, c) * side(a, b, d) <= 0 and side(c, d, a) * side(c, d, b) <= 0:
                raise ValueError("多角形の辺が交差または重複しています")
    if not sum(a[0] * b[1] - a[1] * b[0] for a, b in edges):
        raise ValueError("コマの面積がありません")
    return points


def panel_mask(size: tuple[int, int], polygon: list) -> Image.Image:
    """実寸のLマスク。画素中心が枠内なら白。辺を共有するコマは右端・下端を含めない。"""
    mask = Image.new("L", size)
    edges = [sorted((a, b), key=lambda p: p[1]) for a, b in zip(polygon, polygon[1:] + polygon[:1])]
    ys = [y for x, y in polygon]
    for y in range(min(ys), max(ys)):
        cuts = sorted(math.ceil(x1 + (y + .5 - y1) * (x2 - x1) / (y2 - y1) - .5)
                      for (x1, y1), (x2, y2) in edges if y1 <= y < y2)
        for left, right in zip(cuts[::2], cuts[1::2]):
            if left < right:
                mask.paste(255, (left, y, right, y + 1))
    if not mask.getbbox():
        raise ValueError("表示できる画素のないコマです")
    return mask


def assigned_masks(size: tuple[int, int], panels: list):
    """読順の早いコマに重なりを割り当てる。最後に未指定領域があれば (None, マスク) を返す。"""
    remaining = Image.new("L", size, 255)
    for panel in sorted(panels, key=lambda p: p["order"]):
        mask = ImageChops.multiply(panel_mask(size, panel["polygon"]), remaining)
        if not mask.getbbox():
            raise ValueError(f"コマ{panel['order']}の全体が先のコマに重なっています")
        remaining = ImageChops.subtract(remaining, mask)
        yield panel, mask
    if remaining.getbbox():
        yield None, remaining


def _read(root: Path, name: str, *, saved: bool) -> tuple[dict, Image.Image]:
    data = json.loads(project_path(root, name).read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict) or type(data.get("page")) is not int or data["page"] < 1:
        raise ValueError("page は1以上の整数にしてください")
    if saved and (type(data.get("schema_version")) is not int or data["schema_version"] != 1):
        raise ValueError("実測記録の版が未対応です。record で保存した記録を指定してください")
    if not saved and set(data) != {"page", "image", "panels"}:
        raise ValueError("記録の入力は page、image、panels の3項目です。保存した記録とは分けてください")
    path = project_path(root, data.get("image"))
    if not path.is_file():
        raise ValueError("採用PNGのファイルを指定してください")
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if saved and data.get("sha256") != digest:
        raise ValueError("採用PNGのSHA-256が記録と異なります。画像を見直し、新しい版を記録してください")
    with Image.open(BytesIO(raw), formats=["PNG"]) as src:
        if src.width * src.height > 64_000_000 or max(src.size) > 30000:
            raise ValueError("ページ寸法が大きすぎます")
        if src.n_frames != 1 or src.getexif().get(274, 1) != 1:
            raise ValueError("向き補正を必要としない静止PNGを指定してください")
        if saved and data.get("size") != list(src.size):
            raise ValueError("採用PNGの実寸が記録と異なります")
        page = src.convert("RGBA")
    panels = data.get("panels")
    if not isinstance(panels, list) or not panels:
        raise ValueError("panels に記録するコマを指定してください")
    by_order = {}
    for p in panels:
        order = p.get("order") if isinstance(p, dict) else None
        if type(order) is not int or order < 1 or order in by_order:
            raise ValueError("読み順 order は重複しない1以上の整数にしてください")
        by_order[order] = _polygon(p, page.size)
    record = dict(schema_version=1, page=data["page"], image=path.relative_to(root.resolve()).as_posix(),
                  size=list(page.size), sha256=digest,
                  panels=[dict(order=n, polygon=by_order[n]) for n in sorted(by_order)])
    return record, page


def load_actual(root: Path, actual: str) -> tuple[dict, Image.Image]:
    """原稿の版と実寸を照合し、実測記録とその照合に使った画像を返す。"""
    return _read(root, actual, saved=True)


def read_panel(root: Path, actual: str, order: int, page: int | None = None) -> tuple[Image.Image, Image.Image]:
    record, image = load_actual(root, actual)
    if page is not None and (type(page) is not int or page != record["page"]):
        raise ValueError("ページ番号が実測記録と一致しません")
    for panel, assigned in assigned_masks(image.size, record["panels"]):
        if panel is not None and type(order) is int and panel["order"] == order:
            points = panel["polygon"]
            xs, ys = zip(*points)
            box = (min(xs), min(ys), max(xs), max(ys))
            mask = assigned.crop(box)
            # 枠外のRGBも残さず、参照先で別のコマが透けて見えるのを防ぐ。
            result = Image.new("RGBA", mask.size)
            result.paste(image.crop(box), mask=mask)
            return result, mask
    raise ValueError("指定した読み順のコマが実測記録にありません")


def crop_actual(root: Path, actual: str, order: int, region: list | None = None,
                page: int | None = None) -> Image.Image:
    """参照用の透過PNGなどに使う。regionを省くと実測した1コマ全体。"""
    panel, mask = read_panel(root, actual, order, page)
    return panel if region is None else panel.crop(region_box(mask, region))


def _mark(view: Image.Image, panel: dict, mask: Image.Image) -> None:
    draw = ImageDraw.Draw(view)
    width = max(2, min(view.size) // 320)
    try:
        font = ImageFont.load_default(size=max(14, width * 7))
    except TypeError:
        font = ImageFont.load_default()
    points = [(min(x, view.width - 1), min(y, view.height - 1)) for x, y in panel["polygon"]]
    draw.line(points + points[:1], fill="#142536", width=width + 2)
    draw.line(points + points[:1], fill="#ffb52b", width=width)
    # 斜線で分かれた両コマの番号が同じ頂点に重ならないよう、見えている領域内に置く。
    _, rows = mask.getprojection()
    occupied = [y for y, filled in enumerate(rows) if filled]
    y = occupied[len(occupied) // 2]
    row = mask.crop((0, y, view.width, y + 1)).tobytes()
    span = max(row.split(b"\x00"), key=len)
    x = row.index(span) + len(span) // 2
    text = str(panel["order"])
    l, t, r, b = draw.textbbox((0, 0), text, font=font)
    draw.text((x - (l + r) // 2, y - (t + b) // 2), text, fill="white", font=font,
              stroke_width=2, stroke_fill="#142536")


def _target(root: Path, name: str, suffix: str) -> Path:
    path = project_path(root, name)
    if path.suffix.lower() != suffix or path.exists():
        raise ValueError(f"既存ファイルと重ならない {suffix} を指定してください: {name}")
    return path


def _save_png(path: Path, image: Image.Image) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        image.save(stream, format="PNG")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    record = commands.add_parser("record", help="採用PNGの実測位置を新規記録")
    record.add_argument("--spec", required=True, help="ページ番号・PNG・実寸座標のJSON")
    record.add_argument("--output", required=True, help="実測記録のJSON")
    record.add_argument("--preview", help="枠線と読み順を重ねた確認用PNG")
    crop = commands.add_parser("crop", help="実測記録からコマを切り出す")
    crop.add_argument("--actual", required=True, help="実測記録のJSON")
    crop.add_argument("--order", required=True, type=int, help="コマの読み順")
    crop.add_argument("--region", type=float, nargs=4, help="左・上・右・下（コマ内の比率）")
    crop.add_argument("--output", required=True, help="切り出すPNG")
    args = parser.parse_args()
    root = Path.cwd().resolve()
    try:
        if args.command == "record":
            output = _target(root, args.output, ".json")
            preview = _target(root, args.preview, ".png") if args.preview is not None else None
            data, image = _read(root, args.spec, saved=False)
            # 保存前に重なりを含め、どのコマにも表示可能な画素があることを確認。
            for panel, mask in assigned_masks(image.size, data["panels"]):
                if preview and panel is not None:
                    _mark(image, panel, mask)
            output.parent.mkdir(parents=True, exist_ok=True)
            with output.open("x", encoding="utf-8") as stream:
                json.dump(data, stream, ensure_ascii=False, indent=2)
                stream.write("\n")
            if preview:
                _save_png(preview, image)
        else:
            output = _target(root, args.output, ".png")
            _save_png(output, crop_actual(root, args.actual, args.order, args.region))
        print(f"保存しました: {args.output}")
    except (OSError, ValueError, Image.DecompressionBombError) as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()
