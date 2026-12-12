"""伏線・小物の登場コマを指定順に並べた確認用PNGを作る。Python 3.10以上とPillowを使用。"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont, ImageOps
except ImportError:
    raise SystemExit("コマ比較にはPillowが必要です。docs/SETUP.md を参照してください。")


if __package__:
    from .actual_panels import project_path, read_panel, region_box
else:
    from actual_panels import project_path, read_panel, region_box


def numbers(values, count: int) -> list:
    if not isinstance(values, list) or len(values) != count or not all(
        type(v) in (float, int) and math.isfinite(v) for v in values
    ):
        raise ValueError(f"座標・寸法には有限の数値を{count}個指定してください")
    return values


def extract_design(root: Path, item: dict) -> tuple[Image.Image, Image.Image]:
    layout = json.loads(project_path(root, item["layout"]).read_text(encoding="utf-8-sig"))
    size = layout["dimensions"]["working"]
    w, h = numbers([size["width"], size["height"]], 2)
    if min(w, h) <= 0:
        raise ValueError("枠配置の幅・高さは正の数にしてください")
    panels = [p for p in layout["template"]["panels"] if p["order"] == item["order"]]
    if len(panels) != 1:
        raise ValueError("指定した読み順のコマがないか、重複しています")
    points = [numbers(p, 2) for p in panels[0]["polygon"]]
    if len(points) < 3:
        raise ValueError("コマの頂点が足りません")
    dx, dy = numbers(item.get("offset", [0, 0]), 2)
    with Image.open(project_path(root, item["image"])) as src:
        page = ImageOps.exif_transpose(src)
        # 縦横を別々に実寸に換算した後、実画像で測ったずれを補う。
        poly = [(x / w * page.width + dx, y / h * page.height + dy) for x, y in points]
        xs, ys = zip(*poly)
        left, top = max(0, math.floor(min(xs))), max(0, math.floor(min(ys)))
        right, bottom = min(page.width, math.ceil(max(xs))), min(page.height, math.ceil(max(ys)))
        if right <= left or bottom <= top:
            raise ValueError("コマが画像外です。枠配置と offset を確認してください")
        art = page.crop((left, top, right, bottom)).convert("RGBA")

    # 斜めの枠の外に見える別のコマを隠す。透過画素は白地に合成する。
    mask = Image.new("L", art.size)
    ImageDraw.Draw(mask).polygon([(x - left, y - top) for x, y in poly], fill=255)
    if not mask.getbbox():
        raise ValueError("コマが画像と重なりません")
    panel = Image.new("RGB", art.size, "white")
    panel.paste(art, mask=art.getchannel("A"))
    panel.paste("white", (0, 0, *art.size), ImageOps.invert(mask))
    return panel, mask


def extract(root: Path, item: dict) -> tuple[Image.Image, tuple | None]:
    if "actual" in item:
        if any(key in item for key in ("layout", "image", "offset")):
            raise ValueError("実測記録 actual と設計時の layout・image・offset を併記しないでください")
        art, mask = read_panel(root, item["actual"], item["order"], item["page"])
        panel = Image.new("RGB", art.size, "white")
        panel.paste(art, mask=art.getchannel("A"))
    else:
        panel, mask = extract_design(root, item)
    return panel, region_box(mask, item["region"]) if "region" in item else None


def compose(root: Path, items: list) -> Image.Image:
    if not isinstance(items, list) or not items or not all(isinstance(i, dict) for i in items):
        raise ValueError("比較するコマを登場順にJSON配列で指定してください")
    cols = min(3, len(items))
    width, height = 460, 340
    stride = height * (2 if any("region" in i for i in items) else 1) + 52
    size = (cols * width, math.ceil(len(items) / cols) * stride)
    if size[0] * size[1] > 64_000_000:
        raise ValueError("比較画像が大きすぎます。複数に分けてください")
    sheet = Image.new("RGB", size, "#edf1f4")
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.load_default(size=22)
    except TypeError:  # Pillow 10.0以前
        font = ImageFont.load_default()
    for index, item in enumerate(items):
        try:
            if any(type(item[k]) is not int or item[k] < 1 for k in ("page", "order")):
                raise ValueError("page と order は1以上の整数にしてください")
            panel, box = extract(root, item)
        except (KeyError, TypeError, OSError, ValueError, OverflowError) as e:
            raise ValueError(f"{index + 1}件目の指定を確認してください: {e}") from e
        row, col = divmod(index, cols)
        x, y = (cols - 1 - col) * width, row * stride
        label = f"{index + 1:02}     P.{item['page']} / {item['order']}"
        draw.text((x + 10, y + 10), label, font=font, fill="#1d3348")
        images = [panel]
        if box:
            images.append(panel.crop(box))
        for level, image in enumerate(images):
            scale = min((width - 20) / image.width, (height - 10) / image.height)
            target = tuple(max(1, round(n * scale)) for n in image.size)
            thumb = image.resize(target, Image.Resampling.LANCZOS)
            px = x + (width - thumb.width) // 2
            py = y + 40 + level * height + (height - thumb.height) // 2
            sheet.paste(thumb, (px, py))
            if box and level == 0:
                # 印は上段だけに描き、拡大部分には重ねない。
                sx, sy = thumb.width / panel.width, thumb.height / panel.height
                draw.rectangle((px + box[0] * sx, py + box[1] * sy,
                                px + box[2] * sx, py + box[3] * sy), outline="#de5225", width=3)
    return sheet


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", required=True, help="登場順のコマ指定JSON")
    parser.add_argument("--output", required=True, help="新規の確認用PNG")
    args = parser.parse_args()
    root = Path.cwd().resolve()
    try:
        output = project_path(root, args.output)
        if output.suffix.lower() != ".png" or output.exists():
            raise ValueError("出力は既存のファイルと重ならない .png を指定してください")
        items = json.loads(project_path(root, args.spec).read_text(encoding="utf-8-sig"))
        sheet = compose(root, items)
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open("xb") as stream:
            sheet.save(stream, format="PNG")
        print(f"比較画像を作成しました（{len(items)}コマ）: {args.output}")
    except (OSError, ValueError, Image.DecompressionBombError) as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()
