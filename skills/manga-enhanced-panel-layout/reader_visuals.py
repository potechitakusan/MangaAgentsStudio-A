"""通読用の汎用図形と作品内だけに置く簡略素材。"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps


KINDS = ("hand", "eye", "oval", "box", "asset")


def load_asset(src):
    """作品ごとの通読素材だけを読む。リンクや別フォルダへの参照は許可しない。"""
    if not isinstance(src, str) or ":" in src or "\\" in src or "\0" in src:
        raise ValueError("src に作品内の assets/reader/ 以下のPNGを指定してください。")
    parts = src.split("/")
    if (parts[:2] != ["assets", "reader"] or any(not p or p.startswith(".") or p != p.strip()
                                                or p.endswith(".") for p in parts)
            or Path(src).suffix.lower() != ".png"):
        raise ValueError("src に作品内の assets/reader/ 以下のPNGを指定してください。")
    path = Path.cwd().resolve() / src
    if path.resolve() != path or not path.is_file():
        raise ValueError(f"実在する通読素材を直接指定してください。{src}")
    with Image.open(path, formats=["PNG"]) as image:
        if image.n_frames != 1 or max(image.size) > 2048:
            raise ValueError("通読素材は長辺2048px以下の静止PNGにしてください。")
        # パレットの透過も反映し、文字メタデータをページに引き継がない。
        return image.convert("RGBA").convert("LA")


def check_visuals(panel, assets=None):
    """書き出し前に採用案だけを確認。素材は通読版の出力中だけ共有する。"""
    if assets is None:
        assets = {}

    def unit(v):
        return type(v) in (int, float) and 0 <= v <= 1

    items = panel.get("visuals", [])
    where = f"コマ{panel.get('index', '?')} の visuals"
    if not isinstance(items, list):
        raise ValueError(f"{where} を配列にしてください。")
    for number, item in enumerate(items, 1):
        tag = f"{where} の{number}件目"
        if not isinstance(item, dict) or item.get("kind") not in KINDS:
            raise ValueError(f"{tag} の kind は {' / '.join(KINDS)} から選んでください。")
        kind = item["kind"]
        x, y = item.get("x", 0.5), item.get("y", 0.5)
        if not unit(x) or not unit(y):
            raise ValueError(f"{tag} の中心 x, y は0〜1で指定してください。")
        size = item.get("size", 0.6)
        if type(size) not in (int, float) or not 0 < size <= 2:
            raise ValueError(f"{tag} の size は0より大きく2以下にしてください。")
        angle = item.get("rotate", 0)
        if type(angle) not in (int, float) or not -360 <= angle <= 360 or type(item.get("flip", False)) is not bool:
            raise ValueError(f"{tag} の rotate は±360度以内、flip は真偽値で指定してください。")
        if "facing" in item and (kind not in ("hand", "eye") or item["facing"] not in ("left", "right")):
            raise ValueError(f"{tag} の facing は hand / eye に left または right を指定してください。")
        if "mark" in item and (kind not in ("box", "oval") or item["mark"] != "dot"):
            raise ValueError(f"{tag} の mark は box / oval に dot を使えます。")
        if "to" in item:
            target = item["to"]
            if (kind not in ("hand", "eye") or not isinstance(target, list) or len(target) != 2
                    or not all(unit(v) for v in target) or target == [x, y] or angle or item.get("flip")):
                raise ValueError(f"{tag} の to は手・目から見た目標 [x,y] を0〜1で指定し、回転・反転と併用しないでください。")
        if kind == "asset":
            src = item.get("src")
            try:
                if not isinstance(src, str):
                    raise ValueError("src に素材の相対パスを指定してください。")
                if src not in assets:
                    assets[src] = load_asset(src)
            except (ValueError, OSError, RuntimeError, Image.DecompressionBombError) as exc:
                raise ValueError(f"{tag} の通読素材を確認してください。{exc}") from exc
        elif "src" in item:
            raise ValueError(f"{tag} の src は asset 専用です。")
    return assets


def schematic(item, dx, dy):
    """図形と接点を簡略化する。個別の対象の形は作品側の素材に任せる。"""
    kind = item["kind"]
    art = Image.new("LA", (200, 200))
    d = ImageDraw.Draw(art)
    black, white = (0, 255), (255, 255)
    if kind == "hand":
        d.polygon([(28, 77), (63, 77), (87, 61), (185, 61), (196, 72), (185, 83),
                   (130, 83), (138, 111), (123, 143), (68, 143), (28, 130)], fill=black)
        d.line((43, 80, 43, 128), fill=white, width=5)
        for y in (98, 118):
            d.line((99, y, 137, y), fill=white, width=5)
        if "to" in item:
            d.line((2, 87, 19, 87), fill=black, width=6)
            d.line((6, 118, 19, 118), fill=black, width=6)
        art = art.rotate(-math.degrees(math.atan2(dy, dx)), Image.BICUBIC, expand=True)
    elif kind == "eye":
        d.ellipse((2, 48, 198, 152), fill=white, outline=black, width=7)
        length = math.hypot(dx, dy) or 1
        x, y = 100 + 50 * dx / length, 100 + 22 * dy / length
        d.ellipse((x - 26, y - 26, x + 26, y + 26), fill=black)
        d.ellipse((x - 16, y - 16, x, y), fill=white)
    else:
        draw = d.ellipse if kind == "oval" else d.rectangle
        draw((2, 34, 198, 166), fill=black)
        if item.get("mark") == "dot":
            d.ellipse((81, 81, 119, 119), fill=white)
    return art


def draw_visual(layer, item, box, assets):
    """素材の縦横比を保ち、配列順に重ねる。最後に人物と共通のコマ枠で切り取る。"""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    x, y = item.get("x", 0.5), item.get("y", 0.5)
    if item["kind"] == "asset":
        art = assets[item["src"]]
    else:
        dx, dy = (-1 if item.get("facing") == "left" else 1), 0
        if "to" in item:
            tx, ty = item["to"]
            dx, dy = (tx - x) * w, (ty - y) * h
        art = schematic(item, dx, dy)
    scale = item.get("size", 0.6) * min(w, h, *layer.size) / max(art.size)
    dims = tuple(max(1, round(v * scale)) for v in art.size)
    art = art.resize(dims, Image.LANCZOS)
    if item.get("flip"):
        art = ImageOps.mirror(art)
    if item.get("rotate"):
        art = art.rotate(-item["rotate"], Image.BICUBIC, expand=True)
    corner = round(x0 + w * x - art.width / 2), round(y0 + h * y - art.height / 2)
    layer.paste(art.getchannel("L"), corner, art.getchannel("A"))
