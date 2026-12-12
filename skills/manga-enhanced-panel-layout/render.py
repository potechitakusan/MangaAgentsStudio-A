"""Draw page layouts (JSON) as schematic storyboard images: panel frames, placement mannequins, empty balloons.

Usage:
  python render.py <layout.json> <out.png> --sheet            the proposals of one file (two or three) in a 2 x 2 grid;
                                                              the free cell holds the grounds of each proposal in words
  python render.py <p1.json> <p2.json> <out.png> --sheet      several pages: one row per file (p1 on top),
                                                              proposals in matching columns
  python render.py <layout.json> <out.png>                    one image per proposal (suffix _1, _2 ...)
  python render.py --reader --out output/reader <p1.json> <p2.json> ...   通読用。詳しくは references/reader.md

A file holds one layout, a list of layouts, or {"proposals": [...]}.
Layout format (coordinates 0..1, x from the left, y from the top; the page is portrait 1 : 1.414):
  {"title": "...", "side": "L" | "R",
   "panels": [{"index": 1, "bbox": [x, y, w, h], "poly": [[x, y], ...] (optional, slanted frame),
               "shot": "close-up", "characters": 1, "facing": "left", "pose": "standing",
               "placement": "center", "tilt": "level", "emphasis": true, "role": "dialogue", "content": "..."}],
   "balloons": [{"panel": 1, "bbox": [x, y, w, h], "kind": "balloon" | "caption_box", "style": "shout" (optional),
                 "text": "the line" (optional; written vertically at the size of the finished page, in red when it does not fit)}],
   "basis_ja": ["two to four short grounds for this proposal, shown on the sheet"]}
The file may carry "adopted": 1 (number of the adopted proposal) and "adopt_reason_ja".

Characters: give each figure a name with "who" (figures: [{"x": 0.3, "who": "name", ...}]) and the file a
"cast" list (all names, in a fixed order). Each character is then drawn in its own colour with a name tag over
the head, the same colour on every page; a balloon with "who" (or a numeric "speaker") gets its speaker's colour.

What the drawing shows: frame positions and sizes; a mannequin per character sized by the shot, shifted by
`placement`, drawn standing / sitting / lying / crouching by `pose`, facing by the cross on the head; the
whole picture inside a panel rotated when `tilt` is slight or strong; a box for a panel about an object
and a horizon for scenery; spiky outlines for shout balloons; a thick frame for the emphasis panel.
Effects (focus lines, heavy black ...) are not drawn; they appear in the blue label with cropping and motion.
Only Pillow is required.
"""
import argparse
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

if __package__:
    from .reader_visuals import check_visuals, draw_visual
else:
    from reader_visuals import check_visuals, draw_visual

try:
    import usage_log
except ImportError:  # the log is optional
    usage_log = None

W, H = 1055, 1491
HEAD = {  # head radius as a share of the panel's shorter side
    "extreme close-up": 0.62, "close-up": 0.40, "bust shot": 0.27, "medium shot": 0.17,
    "full shot": 0.085, "long shot": 0.045,
}
TOP = {"extreme close-up": 0.5, "close-up": 0.48, "bust shot": 0.38, "medium shot": 0.3, "full shot": 0.2, "long shot": 0.45}
TILT = {"slight": 7, "strong": 16}
GREY = (120, 120, 120)
CAST_COLOURS = [(200, 40, 40), (30, 90, 200), (20, 140, 70), (220, 130, 0), (140, 60, 170), (0, 150, 160)]
CAST = {}  # character name -> colour, in order of first appearance (or the order of the file's `cast` list)


def cast_colour(name):
    """One colour per named character, the same in every panel and proposal. From the seventh character on: grey (the name tag still tells them apart)."""
    if not name:
        return GREY
    if name not in CAST:
        CAST[name] = CAST_COLOURS[len(CAST)] if len(CAST) < len(CAST_COLOURS) else GREY
    return CAST[name]


def names_of(p):
    """Names of the figures of a panel: `who` on each figure, or the panel's `figure_names` list."""
    figs = p.get("figures") or []
    extra = p.get("figure_names") or []
    return [f.get("who") or (extra[i] if i < len(extra) else None) for i, f in enumerate(figs)]


def _jp_fonts():
    paths = []
    windir = os.environ.get("WINDIR") or os.environ.get("SystemRoot")
    if windir:
        fonts_dir = os.path.join(windir, "Fonts")
        paths.extend(os.path.join(fonts_dir, name) for name in ("meiryo.ttc", "YuGothM.ttc", "msgothic.ttc"))
    paths.extend([
        "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    ])
    return paths


JP_FONTS = _jp_fonts()  # the first one found is used, so that Japanese titles are not drawn as empty boxes


def font(size):
    for path in JP_FONTS:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:  # old Pillow
        return ImageFont.load_default()


TEXT_SIZE = 0.021  # height of one character of dialogue, as a share of the page width (about 21 px on a 1024 px page)


def text_segments(b):
    return [s for s in str(b.get("text") or "").replace(" ", chr(10)).replace(chr(0x3000), chr(10)).split(chr(10)) if s]


def text_fit(b):
    """Vertical text in a balloon: (rows per column, columns needed, columns available). The usable area is the
    middle 72% of an oval balloon and 88% of a caption box; columns are 1.2 characters apart."""
    x, y, w, h = b["bbox"]
    inner = 0.88 if b.get("kind") == "caption_box" else 0.72
    rows = max(1, int(h * inner / (TEXT_SIZE / 1.414)))
    need = sum(-(-len(s) // rows) for s in text_segments(b))
    return rows, need, max(1, int(w * inner / (TEXT_SIZE * 1.2)))


def px(pt):
    return (pt[0] * W, pt[1] * H)


def panel_poly(p):
    if p.get("poly"):
        return [px(q) for q in p["poly"]]
    x, y, w, h = p["bbox"]
    return [px((x, y)), px((x + w, y)), px((x + w, y + h)), px((x, y + h))]


def head(d, cx, cy, r, facing, lw, col=GREY):
    d.ellipse((cx - r * 0.8, cy - r, cx + r * 0.8, cy + r), outline=col, width=lw)
    if facing == "back":
        return
    off = {"left": -0.35, "three-quarter left": -0.2, "right": 0.35, "three-quarter right": 0.2}.get(facing, 0.0) * r
    up = {"up": -0.35, "down": 0.3}.get(facing, -0.1) * r
    d.line((cx + off, cy - r, cx + off, cy + r), fill=col, width=max(1, lw // 2))
    d.line((cx - r * 0.8, cy + up, cx + r * 0.8, cy + up), fill=col, width=max(1, lw // 2))


def draw_figure(d, cx, cy, r, shot, facing, pose, col=GREY, name=None, body_only=False):
    lw = max(2, int(r * 0.05))
    if not body_only:
        head(d, cx, cy, r, facing, lw, col)
    if pose == "lying" and shot not in ("extreme close-up", "close-up"):
        # head at one end, body stretched out horizontally
        sign = -1 if facing in ("left", "three-quarter left") else 1
        cx = cx + sign * r * 4  # the given x is where the head lies; the body stretches away from it
        d.line((cx - sign * r * 3.2, cy, cx + sign * r * 1.5, cy), fill=col, width=lw)
        d.rectangle((min(cx - sign * r * 3.0, cx + sign * r * 0.2), cy - r * 0.9, max(cx - sign * r * 3.0, cx + sign * r * 0.2), cy + r * 0.9), outline=col, width=lw)
        d.line((cx + sign * r * 0.2, cy - r * 0.5, cx + sign * r * 4.5, cy - r * 0.5), fill=col, width=lw)
        d.line((cx + sign * r * 0.2, cy + r * 0.5, cx + sign * r * 4.5, cy + r * 0.5), fill=col, width=lw)
        return
    if name:  # a name tag over the head, so that the characters can be told apart
        f = font(17)
        tw = d.textlength(name, font=f)
        ty = max(cy - r - 24, 2)
        d.rectangle((cx - tw / 2 - 4, ty, cx + tw / 2 + 4, ty + 22), fill=col)
        d.text((cx, ty + 11), name, fill="white", font=f, anchor="mm")
    if shot == "extreme close-up":
        return
    neck = cy + r
    sh = r * 1.9
    d.line((cx, neck, cx, neck + r * 0.3), fill=col, width=lw)
    d.line((cx - sh, neck + r * 0.9, cx - sh * 0.5, neck + r * 0.3, cx + sh * 0.5, neck + r * 0.3, cx + sh, neck + r * 0.9), fill=col, width=lw)
    if shot in ("close-up", "bust shot"):
        d.line((cx - sh, neck + r * 0.9, cx - sh, neck + r * 3), fill=col, width=lw)
        d.line((cx + sh, neck + r * 0.9, cx + sh, neck + r * 3), fill=col, width=lw)
        return
    torso = 2.0 if pose == "crouching" else 3.2
    hip = neck + r * torso
    d.line((cx - sh, neck + r * 0.9, cx - sh * 0.75, hip), fill=col, width=lw)
    d.line((cx + sh, neck + r * 0.9, cx + sh * 0.75, hip), fill=col, width=lw)
    d.line((cx - sh * 0.75, hip, cx + sh * 0.75, hip), fill=col, width=lw)
    if shot == "medium shot":
        return
    if pose in ("sitting", "crouching"):  # thighs forward, shins down
        knee = sh * 1.6 * (-1 if facing in ("left", "three-quarter left") else 1)
        drop = r * (1.2 if pose == "crouching" else 2.2)
        for s in (-0.5, 0.5):
            d.line((cx + sh * s, hip, cx + sh * s + knee, hip + r * 0.2, cx + sh * s + knee, hip + drop), fill=col, width=lw)
        if pose == "sitting":
            d.line((cx - sh * 1.2, hip + r * 0.3, cx + sh * 1.2, hip + r * 0.3), fill=(170, 170, 170), width=lw)  # seat
        return
    foot = hip + r * 3.6
    d.line((cx - sh * 0.5, hip, cx - sh * 0.6, foot), fill=col, width=lw)
    d.line((cx + sh * 0.5, hip, cx + sh * 0.6, foot), fill=col, width=lw)


def figure_xs(n, placement):
    if n == 1:
        return [{"left": 0.3, "right": 0.7}.get(placement, 0.5)]
    if n == 2 and placement == "split":
        return [0.2, 0.8]
    lo, hi = {"left": (0.08, 0.62), "right": (0.38, 0.92)}.get(placement, (0.0, 1.0))
    return [lo + (hi - lo) * (i + 1) / (n + 1) for i in range(n)]


def spiky(box, points=14):
    x0, y0, x1, y1 = box
    cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    pts = []
    for i in range(points * 2):
        a = math.pi * i / points
        k = 1.0 if i % 2 == 0 else 0.78
        pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    return pts


def draw_overflow(d, p, poly):
    """Something that crosses the frame (a character's arm, an object, a sound effect): a wedge over the line."""
    xs, ys = [q[0] for q in poly], [q[1] for q in poly]
    x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
    f = font(17)
    for o in p.get("overflow", []) or []:
        side = o.get("side", "bottom")
        t = float(o.get("at", 0.5))  # position along that side, 0-1
        s = min(x1 - x0, y1 - y0) * (0.22 if o.get("strength") == "strong" else 0.13)
        if side in ("top", "bottom"):
            cx, cy, sg = x0 + (x1 - x0) * t, (y0 if side == "top" else y1), (-1 if side == "top" else 1)
            tri = [(cx - s * 0.5, cy - sg * s * 0.6), (cx + s * 0.5, cy - sg * s * 0.6), (cx, cy + sg * s * 0.8)]
        else:
            cx, cy, sg = (x0 if side == "left" else x1), y0 + (y1 - y0) * t, (-1 if side == "left" else 1)
            tri = [(cx - sg * s * 0.6, cy - s * 0.5), (cx - sg * s * 0.6, cy + s * 0.5), (cx + sg * s * 0.8, cy)]
        d.polygon(tri, fill="white", outline=(200, 60, 0), width=4)
        label = str(o.get("part") or o.get("what") or "out")
        d.text((tri[0][0] + 4, tri[0][1] + 2), label, fill=(200, 60, 0), font=f)


ROTATE = set("ー―—…‥〜～-－（）()「」『』【】［］[]＝=：:")
SHIFT = set("、。，．")


def draw_vertical(img, b, reader=False):
    """吹き出し本文を縦書きにする。収まらない場合はFalseを返す。
    比較用の図では赤字で縮め、通読用では黒字のまま基準サイズを保つ。"""
    rows, need, avail = text_fit(b)
    if not need:
        return True
    fits = need <= avail
    x, y, w, h = b["bbox"]
    fs = TEXT_SIZE * W
    segs = text_segments(b)
    inner = 0.88 if b.get("kind") == "caption_box" else 0.72
    while not reader and not fits and fs > 9:  # only the annotated preview reduces oversized text
        fs *= 0.9
        rows = max(1, int(h * H * inner / fs))
        if sum(-(-len(s) // rows) for s in segs) <= max(1, int(w * W * inner / (fs * 1.2))):
            break
    colour = "black" if reader or fits else (200, 0, 0)
    f = font(int(fs))
    cols = [s[i:i + rows] for s in segs for i in range(0, len(s), rows)]
    pitch = fs * 1.2
    cx, cy = (x + w / 2) * W, (y + h / 2) * H
    top = cy - max(len(c) for c in cols) * fs / 2
    d = ImageDraw.Draw(img)
    for ci, col in enumerate(cols):
        colx = cx + (len(cols) / 2 - ci - 0.5) * pitch  # centre of this column; the first column is on the right
        for ri, ch in enumerate(col):
            gy = top + ri * fs
            if ch in ROTATE:
                g = Image.new("RGBA", (int(fs * 1.3), int(fs * 1.3)), (0, 0, 0, 0))
                ImageDraw.Draw(g).text((fs * 0.65, fs * 0.65), ch, fill=colour, font=f, anchor="mm")
                g = g.rotate(-90, resample=Image.BICUBIC)
                img.paste(g, (int(colx - fs * 0.65), int(gy - fs * 0.15)), g)
            elif ch in SHIFT:
                d.text((colx + fs * 0.1, gy - fs * 0.5), ch, fill=colour, font=f)
            else:
                d.text((colx, gy + fs / 2), ch, fill=colour, font=f, anchor="mm")
    return fits


HAIR = ("short", "bob", "spiky", "long", "bun", "ponytail")


def reader_head(d, cx, cy, r, facing, hair, gaze, emotion):
    """通読用の顔を描き、傾き補正前の口の位置を返す。"""
    lw = max(1, round(r * 0.045))

    def point(x, y):
        return cx + x * r, cy + y * r

    def oval(x, y, rx, ry, fill, outline=None):
        d.ellipse([point(x - rx, y - ry), point(x + rx, y + ry)], fill=fill, outline=outline, width=lw)

    def line(*pts):
        d.line([point(*pt) for pt in pts], fill="black", width=lw, joint="curve")

    turn = {"left": -0.33, "three-quarter left": -0.18, "right": 0.33, "three-quarter right": 0.18}.get(facing, 0)
    y = {"up": -0.19, "down": 0.26}.get(facing, 0.05)
    ink = "#282828"
    if hair == "bun":
        oval(0, -1.04, 0.38, 0.34, ink)
    elif hair == "ponytail":
        side = -1 if turn > 0 else 1
        oval(side * 0.94, 0.35, 0.32, 0.88, ink)
    elif hair in ("bob", "long"):
        bottom = 0.85 if hair == "bob" else 1.85
        d.polygon([point(-0.87, -0.12), point(0.87, -0.12), point(0.98, bottom), point(-0.98, bottom)], fill=ink)
    elif hair == "spiky":
        spikes = [(-0.8, -0.2), (-1, -0.9), (-0.5, -0.72), (-0.56, -1.28), (-0.1, -0.96),
                  (0.28, -1.32), (0.4, -0.87), (0.95, -1.0), (0.78, -0.2)]
        d.polygon([point(*p) for p in spikes], fill=ink)
    oval(0, -0.12, 0.87, 1.02, ink)
    if facing == "back":
        return point(0, 0.4)
    oval(0.22 * turn, 0.14, 0.75, 0.85, "white", "black")
    fringe = [(-0.82, -0.06), (-0.65, -0.77), (0.64, -0.77), (0.84, -0.06),
              (0.32 + turn, -0.52), (turn, -0.23), (turn - 0.12, -0.41)]
    d.polygon([point(*p) for p in fringe], fill=ink)
    gaze = gaze or facing
    dx = {"left": -0.07, "three-quarter left": -0.05, "right": 0.07, "three-quarter right": 0.05}.get(gaze, 0)
    dy = {"up": -0.05, "down": 0.05}.get(gaze, 0)
    wide = emotion in ("shock", "fear")
    for s in (-1, 1):
        x = turn + s * (0.28 - 0.19 * abs(turn))
        if gaze == "closed":
            line((x - 0.12, y), (x, y + 0.04), (x + 0.12, y))
        else:
            oval(x, y, 0.15, 0.19 if wide else 0.13, "white", "black")
            oval(x + dx, y + dy, 0.052 if wide else 0.071, 0.077, "black")
        slope = 0.12 if emotion in ("anger", "tense", "resolve") else -0.09 if emotion in ("sadness", "fear") else 0
        brow = y - (0.32 if wide else 0.22)
        line((x - s * 0.12, brow + slope / 2), (x + s * 0.13, brow - slope / 2))
    mouth = y + 0.39
    if wide:
        oval(turn, mouth, 0.11, 0.14, "black")
    else:
        curve = 0.11 if emotion in ("joy", "comic") else -0.07 if emotion in ("anger", "sadness", "tense") else 0
        line((turn - 0.16, mouth), (turn, mouth + curve), (turn + 0.16, mouth))
    return point(turn, mouth)


def reader_tail(d, b, box, people):
    """口元までの空きに収まる仮しっぽを描く。話者を推測しない。"""
    speaker, who = b.get("speaker"), b.get("who")
    if (b.get("kind") == "caption_box" or b.get("style") == "thought" or b.get("no_tail_reason")
            or speaker in ("off-panel", "narration")):
        return
    if type(speaker) is int and 1 <= speaker <= len(people):
        candidates = [people[speaker - 1]]
        if who and candidates[0][0] and candidates[0][0] != who:
            candidates = []
    else:
        name = who or speaker
        candidates = [person for person in people if name and person[0] == name]
    if len(candidates) != 1:
        print(f"コマ{b.get('panel')}の話者を特定できないため、仮しっぽを省きました。", file=sys.stderr)
        return
    _, mx, my, r = candidates[0]
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
    distance = math.hypot(mx - cx, my - cy)
    if min(rx, ry, distance) <= 0:
        return
    ux, uy = (mx - cx) / distance, (my - cy) / distance
    edge = 1 / math.hypot(ux / rx, uy / ry)
    length = min(0.06 * W, distance - edge - 0.7 * r)
    if length < 5:
        print(f"コマ{b.get('panel')}の話者と吹き出しが近く、仮しっぽを描けません。", file=sys.stderr)
        return
    # 吹き出しの下に描く。トゲの谷より奥から始める。
    inset = 0.62 if b.get("style") == "shout" else 0.83
    bx, by = cx + ux * edge * inset, cy + uy * edge * inset
    half = min(16, 0.25 * min(rx, ry))
    tail = [(bx - uy * half, by + ux * half), (cx + ux * (edge + length), cy + uy * (edge + length)),
            (bx + uy * half, by - ux * half)]
    d.polygon(tail, fill="white")
    d.line(tail, fill="black", width=3, joint="curve")


def render(layout, reader_cast=None, reader_assets=None):
    reader = reader_cast is not None
    if reader and reader_assets is None:
        reader_assets = {}
        for panel in layout.get("panels", []):
            check_visuals(panel, reader_assets)
    speakers = {}
    img = Image.new("RGB", (W, H), "white")
    for p in layout.get("panels", []):
        poly = panel_poly(p)
        xs, ys = [q[0] for q in poly], [q[1] for q in poly]
        x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
        pw, ph = x1 - x0, y1 - y0
        layer = Image.new("RGB", (W, H), "white")
        d = ImageDraw.Draw(layer)
        shot = p.get("shot", "medium shot")
        n = int(p.get("characters", 0) or 0)
        if not reader or p.get("background") not in ("none", "tone or effect"):
            d.line((x0 - pw, y0 + ph * 0.78, x1 + pw, y0 + ph * 0.78), fill=(205, 205, 205), width=2)
        r = HEAD.get(shot, 0.17) * min(pw, ph)
        if reader and (p.get("figures") or n > 0):
            people = speakers[p["index"]] = []
            figures = p.get("figures") or [{"x": x} for x in figure_xs(min(n, 5), p.get("placement", "center"))]
            names = names_of(p) or p.get("figure_names") or []
            for i, f in enumerate(figures[:6]):
                who = names[i] if i < len(names) else None
                pose = f.get("pose", p.get("pose", "standing"))
                facing = f.get("facing", p.get("facing", "front"))
                scale = {"secondary": 0.85, "background": 0.55}.get(f.get("scale"), 1.0)
                rr = r * (scale if p.get("figures") or not i else 0.9)
                cx = x0 + pw * float(f.get("x", 0.5))
                cy = y0 + ph * (0.6 if pose == "lying" else TOP.get(shot, 0.3))
                draw_figure(d, cx, cy, rr, shot, facing, pose, "black", body_only=True)
                hair = f.get("hair") or reader_cast.get(who, HAIR[i % len(HAIR)])
                emotion = f.get("emotion", p.get("emotion") if len(figures) == 1 else "neutral")
                mx, my = reader_head(d, cx, cy, rr, facing, hair, f.get("gaze"), emotion)
                # 口元を画像と同じ中心・角度で回してから、ページ上の吹き出しと結ぶ。
                if p.get("tilt") in TILT:
                    angle = math.radians(TILT[p["tilt"]])
                    ox, oy = (x0 + x1) / 2, (y0 + y1) / 2
                    dx, dy = mx - ox, my - oy
                    mx = ox + dx * math.cos(angle) + dy * math.sin(angle)
                    my = oy - dx * math.sin(angle) + dy * math.cos(angle)
                people.append((who, mx, my, rr))
        elif p.get("figures"):  # one entry per person: where they are, how they are posed
            names = names_of(p)
            for fi, f in enumerate(p["figures"][:6]):
                pose = {"walking": "standing", "running": "standing", "leaning": "standing", "partial": "standing"}.get(f.get("pose"), f.get("pose", "standing"))
                rr = r * {"secondary": 0.85, "background": 0.55}.get(f.get("scale"), 1.0)
                cy = y0 + ph * (0.6 if pose == "lying" else TOP.get(shot, 0.3))
                draw_figure(d, x0 + pw * float(f.get("x", 0.5)), cy, rr, shot, f.get("facing", p.get("facing", "front")), pose,
                            cast_colour(names[fi]), names[fi])
        elif n > 0:
            k = min(n, 5)
            for i, fx in enumerate(figure_xs(k, p.get("placement", "center"))):
                cy = y0 + ph * (0.6 if p.get("pose") == "lying" else TOP.get(shot, 0.3))
                draw_figure(d, x0 + pw * fx, cy, r if i == 0 else r * 0.9, shot, p.get("facing", "front"), p.get("pose", "standing"))
        elif p.get("role") in ("object", "insert") and not (reader and p.get("visuals")):
            s = min(pw, ph) * {"extreme close-up": 0.42, "close-up": 0.3, "bust shot": 0.24}.get(shot, 0.16)
            d.rectangle((x0 + pw / 2 - s, y0 + ph / 2 - s * 0.7, x0 + pw / 2 + s, y0 + ph / 2 + s * 0.7), outline=GREY, width=3)
            d.line((x0 + pw / 2 - s, y0 + ph / 2 - s * 0.7, x0 + pw / 2 + s, y0 + ph / 2 + s * 0.7), fill=(190, 190, 190), width=2)
        if reader:
            for item in p.get("visuals", []):
                draw_visual(layer, item, (x0, y0, x1, y1), reader_assets)
        if p.get("tilt") in TILT:  # a Dutch angle: turn the whole picture inside the frame
            layer = layer.rotate(TILT[p["tilt"]], center=((x0 + x1) / 2, (y0 + y1) / 2), fillcolor="white", resample=Image.BICUBIC)
        mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mask).polygon(poly, fill=255)
        img.paste(layer, (0, 0), mask)
    d = ImageDraw.Draw(img)
    for p in layout.get("panels", []):
        poly = panel_poly(p)
        if not p.get("frameless"):
            d.line(poly + [poly[0]], fill="black", width=10 if p.get("emphasis") else 5, joint="curve")
        if reader:
            continue
        if p.get("showpiece"):  # the panel that draws the reader in: a gold inner frame and a tag
            xs_, ys_ = [q[0] for q in poly], [q[1] for q in poly]
            d.rectangle((min(xs_) + 9, min(ys_) + 9, max(xs_) - 9, max(ys_) - 9), outline=(215, 160, 0), width=5)
            fs_ = font(22)
            d.rectangle((max(xs_) - 118, max(ys_) - 44, max(xs_) - 12, max(ys_) - 12), fill=(215, 160, 0))
            d.text((max(xs_) - 65, max(ys_) - 28), "魅せゴマ", fill="white", font=fs_, anchor="mm")
        draw_overflow(d, p, poly)
    by_index = {p.get("index"): p for p in layout.get("panels", [])}
    for b in layout.get("balloons", []):
        x, y, w, h = b["bbox"]
        box = (x * W, y * H, (x + w) * W, (y + h) * H)
        who = b.get("who")  # the speaker's name, or the number of the speaker among the panel's figures
        if not who and isinstance(b.get("speaker"), int):
            names = names_of(by_index.get(b.get("panel"), {}))
            who = names[b["speaker"] - 1] if 0 < b["speaker"] <= len(names) else None
        line = cast_colour(who) if not reader and who in CAST else "black"
        if reader:
            reader_tail(d, b, box, speakers.get(b.get("panel"), []))
            if not text_segments(b):
                print(f"コマ{b.get('panel')}に本文のない吹き出しがあります。", file=sys.stderr)
        if b.get("kind") == "caption_box":
            d.rectangle(box, fill="white", outline=line, width=4)
        elif b.get("style") == "shout":
            d.polygon(spiky(box), fill="white", outline=line, width=4)
        else:
            d.ellipse(box, fill="white", outline=line, width=4)
        if b.get("text") and not draw_vertical(img, b, reader):
            if reader:
                print(f"コマ{b.get('panel')}の文字が収まりません。文字の大きさは維持しました。", file=sys.stderr)
            else:
                d.rectangle(box, outline=(200, 0, 0), width=3)
    if reader:
        return img
    f = font(19)
    for p in layout.get("panels", []):
        poly = panel_poly(p)
        xs, ys = [q[0] for q in poly], [q[1] for q in poly]
        extra = []
        if p.get("background") in ("none", "tone or effect", "partial"):
            extra.append(f"bg {p['background']}")
        if p.get("tilt") in TILT:
            extra.append(f"tilt {p['tilt']}")
        if p.get("camera_height") not in (None, "eye level"):
            extra.append(f"cam {p['camera_height']}")
        if p.get("cropping") not in (None, "none"):
            extra.append(p["cropping"])
        if p.get("motion") not in (None, "none"):
            extra.append(f"move {p['motion']}")
        extra += list(p.get("effects", []))[:2]
        lines = [f"{p.get('index', '?')} {p.get('shot', '')}" + (" *" if p.get("emphasis") else "")]
        if extra:
            lines.append(", ".join(extra))
        ty = min(ys) + 9
        for text in lines:
            room = max(xs) - min(xs) - 22
            while len(text) > 3 and d.textlength(text, font=f) > room:
                text = text[:-2].rstrip(" ,") + "…"
            tw = d.textlength(text, font=f)
            d.rectangle((min(xs) + 8, ty - 1, min(xs) + 14 + tw, ty + 22), fill="white")
            d.text((min(xs) + 11, ty), text, fill=(0, 70, 200), font=f)
            ty += 23
    return img


SHOT_JA = {"extreme close-up": "部分のアップ", "close-up": "寄り", "bust shot": "胸上", "medium shot": "腰上", "full shot": "全身", "long shot": "ロング"}


def wrap(d, text, f, width):
    out, line = [], ""
    for ch in str(text):
        if ch == chr(10) or d.textlength(line + ch, font=f) > width:
            out.append(line)
            line = "" if ch == chr(10) else ch
        else:
            line += ch
    return out + ([line] if line else [])


def facts(lay):
    """What can be counted from the proposal itself: panels, bleeds, panels without a place, slanted frames, the big panel, text that does not fit."""
    ps = lay.get("panels", [])
    pts = lambda p: p.get("poly") or [[p["bbox"][0], p["bbox"][1]], [p["bbox"][0] + p["bbox"][2], p["bbox"][1] + p["bbox"][3]]]
    bleed = sum(1 for p in ps if any(v < 0.004 or v > 0.996 for q in pts(p) for v in q))
    nop = sum(1 for p in ps if p.get("background") in ("none", "tone or effect"))
    s = f"コマ{len(ps)}／端まで{bleed}／場所なし{nop}／斜め{sum(1 for p in ps if p.get('poly'))}"
    for p in ps:
        if p.get("showpiece"):
            s += f"／魅せゴマ コマ{p.get('index')}" + (f"（{p['showpiece_ja']}）" if p.get("showpiece_ja") else "")
    big = [p for p in ps if p.get("emphasis")]
    if big:
        s += "／見せ場 " + "、".join(f"コマ{p.get('index')}（{SHOT_JA.get(p.get('shot'), p.get('shot', ''))}）" for p in big)
    bad = [str(b.get("panel")) for b in lay.get("balloons", []) if b.get("text") and text_fit(b)[1] > text_fit(b)[2]]
    return s, ("文字が入りきらないフキダシ（赤字）: コマ" + "、".join(bad)) if bad else ""


def grid_sheet(data, layouts, out):
    """Up to three proposals in a 2 x 2 grid; the fourth cell holds the grounds for each proposal in words."""
    for name in (data.get("cast") or []) if isinstance(data, dict) else []:
        cast_colour(name)  # fix the colours in the order of the cast list, so that they stay the same on every page
    s = 0.75
    tw, th, head_h, gap = int(W * s), int(H * s), 36, 14
    canvas = Image.new("RGB", (2 * tw + gap, 2 * (th + head_h) + gap), "white")
    d = ImageDraw.Draw(canvas)
    f, fb, fsmall = font(21), font(24), font(19)
    adopted = data.get("adopted") if isinstance(data, dict) else None
    for i, lay in enumerate(layouts[:3]):
        x, y = (i % 2) * (tw + gap), (i // 2) * (th + head_h + gap)
        canvas.paste(render(lay).resize((tw, th), Image.LANCZOS), (x, y + head_h))
        d.rectangle((x, y + head_h, x + tw - 1, y + head_h + th - 1), outline=(150, 150, 150))
        d.text((x + 4, y + 5), ("★採用 " if adopted == i + 1 else "") + str(lay.get("title", f"案{i + 1}"))[:40], fill="black", font=fb)
    x, y = tw + gap + 18, th + head_h + gap + 8
    width = tw - 36
    if CAST:  # legend: who has which colour
        lx = x
        for name, col in CAST.items():
            w_ = d.textlength(name, font=f)
            if lx + w_ + 40 > x + width:
                lx, y = x, y + 30
            d.rectangle((lx, y + 4, lx + 18, y + 22), fill=col)
            d.text((lx + 24, y), name, fill="black", font=f)
            lx += w_ + 44
        y += 38
    d.text((x, y), "コマ選定の根拠の概要" + (f"（{data.get('scene')}）" if isinstance(data, dict) and data.get("scene") else ""), fill="black", font=fb)
    y += 44
    limit = canvas.size[1] - 30
    for i, lay in enumerate(layouts[:3]):
        blocks = [(fb, (0, 60, 160), ("★採用 " if adopted == i + 1 else "") + str(lay.get("title", f"案{i + 1}"))),
                  (f, "black", "狙い: " + str(lay.get("intent_ja", "")))]
        basis = lay.get("basis_ja") or []
        if isinstance(basis, str):
            basis = [basis]
        if not basis:  # older files: fall back to the eye path and the reason of the emphasised panel
            eye = (lay.get("page") or {}).get("eye_path_ja")
            basis = ([f"視線: {eye}"] if eye else []) + [f"コマ{p.get('index')}: {p.get('why')}" for p in lay.get("panels", []) if p.get("emphasis") and p.get("why")]
        blocks += [(f, "black", "・" + str(t)) for t in basis[:4]]
        cnt, bad = facts(lay)
        blocks.append((fsmall, (90, 90, 90), cnt))
        if bad:
            blocks.append((fsmall, (200, 0, 0), bad))
        for fnt, col, text in blocks:
            for line in wrap(d, text, fnt, width):
                if y > limit:
                    break
                d.text((x, y), line, fill=col, font=fnt)
                y += int(fnt.size * 1.35)
        y += 14
    why = isinstance(data, dict) and data.get("adopt_reason_ja")
    if why:
        for line in wrap(d, "採用の理由: " + str(why), f, width):
            if y > limit:
                break
            d.text((x, y), line, fill="black", font=f)
            y += 28
    canvas.save(out)
    print(f"rendered {min(len(layouts), 3)} layout(s) in a 2 x 2 sheet -> {out}")


def load(path):
    data = json.load(open(path, encoding="utf-8"))
    return data if isinstance(data, list) else data.get("proposals", [data])


def reader_main():
    parser = argparse.ArgumentParser(description="採用したネームを注記なしで通読するためのPNGをページ順に作る")
    parser.add_argument("--reader", action="store_true")
    parser.add_argument("--out", required=True, help="新規または空の出力フォルダ")
    parser.add_argument("--display-width", type=int, default=390, help="縮小版の幅。既定は390px")
    parser.add_argument("--page-numbers", help="部分出力時のページ番号。例 1,3,5")
    parser.add_argument("pages", nargs="+", help="読ませる順の提案JSON")
    args = parser.parse_args()
    numbers = range(1, len(args.pages) + 1)
    if args.page_numbers is not None:
        parts = [value.strip() for value in args.page_numbers.split(",")]
        if len(parts) != len(args.pages) or not all(value.isdecimal() for value in parts):
            parser.error("--page-numbers に入力と同じ数のページ番号をカンマ区切りで指定してください。")
        numbers = [int(value) for value in parts]
        if numbers[0] < 1 or any(a >= b for a, b in zip(numbers, numbers[1:])):
            parser.error("--page-numbers は1以上の整数で、重複のない昇順にしてください。")
    if not 1 <= args.display_width < W:
        parser.error(f"縮小幅は1〜{W - 1}pxで指定してください。")
    if os.path.exists(args.out) and (not os.path.isdir(args.out) or os.listdir(args.out)):
        parser.error(f"新規または空の出力フォルダを指定してください。{args.out}")
    layouts, cast, assets = [], {}, {}
    for path in args.pages:
        with open(path, encoding="utf-8-sig") as source:
            data = json.load(source)
        if isinstance(data, list):
            data = {"proposals": data}
        proposals = data.get("proposals", [data])
        adopted = data.get("adopted", 1 if len(proposals) == 1 else None)
        if type(adopted) is not int or not 1 <= adopted <= len(proposals):
            parser.error(f"{path} の adopted に採用案の番号（1〜{len(proposals)}）が必要です。")
        layout = proposals[adopted - 1]
        if not layout.get("panels"):
            parser.error(f"{path} の採用案にコマがありません。")
        layouts.append(layout)
        for name in data.get("cast") or []:
            cast.setdefault(name, HAIR[len(cast) % len(HAIR)])
        for panel in layout["panels"]:
            try:
                check_visuals(panel, assets)
            except ValueError as exc:
                parser.error(f"{path} の{exc}")
            for name in names_of(panel) or panel.get("figure_names") or []:
                if name:
                    cast.setdefault(name, HAIR[len(cast) % len(HAIR)])
    if not any(os.path.isfile(path) for path in JP_FONTS):
        print("日本語フォントが見つかりません。文字の欠けや代替表示がないか確認してください。", file=sys.stderr)
    display = os.path.join(args.out, "display")
    os.makedirs(display)
    width = args.display_width
    for number, layout in zip(numbers, layouts):
        filename = f"page-{number:03d}.png"
        print(f"{filename} を作成中", file=sys.stderr)
        for panel in layout["panels"]:
            if not panel.get("visuals"):
                continue
            poly = panel_poly(panel)
            xs, ys = zip(*poly)
            short = min(max(xs) - min(xs), max(ys) - min(ys)) * width / W
            for i, item in enumerate(panel.get("visuals", []), 1):
                if short * item.get("size", 0.6) < (40 if item.get("mark") else 20):
                    print(f"コマ{panel.get('index')} の visuals の{i}件目が縮小版で小さくなります。"
                          "形や印を見分けられるか確認してください。", file=sys.stderr)
        page = render(layout, reader_cast=cast, reader_assets=assets)
        page.save(os.path.join(args.out, filename))
        page.resize((width, round(H * width / W)), Image.LANCZOS).save(os.path.join(display, filename))
    print(f"通読用ネームを{len(layouts)}ページ作成しました。{args.out}（縮小版は display）")


def main():
    if "--reader" in sys.argv[1:]:
        return reader_main()
    args = [a for a in sys.argv[1:] if a != "--sheet"]
    sheet = "--sheet" in sys.argv
    out, files = args[-1], args[:-1]
    rows = [load(f) for f in files]
    if not (sheet or len(files) > 1 or len(rows[0]) == 1):
        for i, lay in enumerate(rows[0]):
            render(lay).save(out.replace(".png", f"_{i + 1}.png"))
        print(f"rendered {len(rows[0])} layout(s) -> {out}")
        return
    if len(files) == 1 and 2 <= len(rows[0]) <= 3:
        grid_sheet(json.load(open(files[0], encoding="utf-8")), rows[0], out)
        return
    cols = max(len(r) for r in rows)
    s = 0.5 if cols > 1 or len(rows) > 1 else 1.0
    tw, th, head_h = int(W * s), int(H * s), 34
    canvas = Image.new("RGB", (cols * (tw + 12) - 12, len(rows) * (th + head_h + 10) - 10), "white")
    d = ImageDraw.Draw(canvas)
    f = font(18)
    for ri, layouts in enumerate(rows):
        y = ri * (th + head_h + 10)
        for ci, lay in enumerate(layouts):
            x = ci * (tw + 12)
            canvas.paste(render(lay).resize((tw, th), Image.LANCZOS), (x, y + head_h))
            d.rectangle((x, y + head_h, x + tw - 1, y + head_h + th - 1), outline=(180, 180, 180))
            side = {"R": " [right page, read first]", "L": " [left page, page turn follows]", "none": " [single page, no binding side]"}.get(lay.get("side"), "")
            d.text((x + 4, y + 7), (str(lay.get("title", f"layout {ci + 1}")) + side)[:78], fill="black", font=f)
    canvas.save(out)
    print(f"rendered {sum(len(r) for r in rows)} layout(s) in {len(rows)} row(s) -> {out}")


if __name__ == "__main__":
    if usage_log:
        usage_log.record(__file__)
    main()
