"""選んだ1案を、漫画制作キットのページ配置（px座標の多角形・読み順）と番号付き参照画像に書き出す。

  python export_kit_layout.py <proposals.json> --proposal 2 --canvas 1024 1536 --output output/layout/page-001-v1
                              [--config config/page-layout.json]

入力は強化版コマ割りの提案JSON（コマの bbox は 0〜1 のページ比。`poly` があれば斜めの枠）。
`--proposal` は1から数えた案の番号。出力先は新しいフォルダにする。

- layout.json: 枠配置寸法、コマごとの多角形（px）、読み順、端まで伸ばす辺、内容、撮り方とその理由、フキダシの位置。
  キットの組版・ページ組み立て（typeset_manga.py、novelai_batch.py、pixai_batch.py）が読む `dimensions`・`page`・`template` も入る
- frames.svg: 透明なコマ枠（枠線の太さは page-layout.json の frameStroke を寸法に合わせて換算）
- reference.png: imagegenへ渡す番号付きの参照画像（色面と番号は説明用。完成画像には描かせない）
- panel-notes.md: コマごとの内容と根拠の表（ページ別記録と生成指示の下書きに使う）
- typeset-draft.json: 全発言に文字番号・本文・話者があるページの別組版用下書き

ページ端に達する辺（0 または 1）はそのまま端まで伸ばす（断ち切り）。端に達しない外周の辺が基本枠の外に
出ている場合は警告だけ出す。文字は参照画像に描かない。Pillow が必要（reference.png の描画）。
"""
import argparse
import json
import os
import sys

try:
    import usage_log
except ImportError:  # the log is optional
    usage_log = None

SIDES = (("top", 1, 0.0), ("bottom", 1, 1.0), ("left", 0, 0.0), ("right", 0, 1.0))
FILLS = [(255, 236, 214), (220, 238, 255), (226, 245, 221), (245, 225, 245), (255, 248, 200), (225, 240, 240), (240, 230, 220), (232, 232, 250)]
BG_JA = {"none": "背景は描かない。人物・物の後ろは白地のまま（壁・床・空・雨・小物を入れない）",
         "tone or effect": "場所は描かない。後ろはトーン・ベタ・集中線などの効果だけ",
         "partial": "場所は小道具か壁1面など、手掛かり1〜2点だけ描く",
         "full": "場所をしっかり描く", "not applicable": "画面いっぱいの物・風景"}
BG_COLOR_JA = {"none": "背景は描かない。人物・物の後ろは白か、ごく淡い単色の色面だけ（壁・床・空・小物を入れない）",
               "tone or effect": "場所は描かない。後ろは単色の色面・グラデーション・集中線などの効果だけ（色は場面の気分に合わせる）"}


def outline(p):
    if p.get("poly"):
        return [[float(x), float(y)] for x, y in p["poly"]]
    x, y, w, h = p["bbox"]
    return [[x, y], [x + w, y], [x + w, y + h], [x, y + h]]


def bleed_sides(poly):
    out = []
    for name, axis, edge in SIDES:
        if any(abs(pt[axis] - edge) < 0.004 for pt in poly):
            out.append(name)
    return out


def write_draft(output, balloons, width):
    """採用案から仮配置を作る。しっぽと保護領域は実際の絵を見て補う。"""
    if not balloons or not all(b.get("id") and b.get("text") and b.get("who") for b in balloons):
        return
    order = {}
    entries = []
    for b in balloons:
        panel = b["panel"]
        order[panel] = order.get(panel, 0) + 1
        x, y, w, h = b["bbox"]
        kind = "narration" if b.get("kind") == "caption_box" else (
            "shout" if b.get("style") == "shout" else "speech")
        entries.append(dict(id=b["id"], panel=panel, order=order[panel], speaker=b["who"],
                            kind=b.get("typeset_kind", kind), text=b["text"], center=[x+w/2, y+h/2],
                            **{k: b[k] for k in ("group", "no_tail_reason") if b.get(k)}))
    draft = dict(schema_version=1, layout=os.path.relpath(os.path.join(output, "layout.json")).replace(os.sep, "/"),
                 text={"size": max(1, round(width * 0.021))}, balloons=entries)
    with open(os.path.join(output, "typeset-draft.json"), "w", encoding="utf-8") as f:
        json.dump(draft, f, ensure_ascii=False, indent=2)


def main():
    ap = argparse.ArgumentParser(description="強化版コマ割りの1案をキットのページ配置へ書き出す")
    ap.add_argument("proposals")
    ap.add_argument("--proposal", type=int, help="省略時は adopted。未指定の従来データは案1")
    ap.add_argument("--canvas", type=int, nargs=2, metavar=("W", "H"), required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--config", default="config/page-layout.json")
    ap.add_argument("--color", action="store_true", help="the work is in colour: word the background instructions for colour")
    a = ap.parse_args()
    d = json.load(open(a.proposals, encoding="utf-8"))
    lays = d if isinstance(d, list) else d.get("proposals", [d])
    if a.proposal is None:
        a.proposal = d.get("adopted", 1) if isinstance(d, dict) else 1
    if type(a.proposal) is not int or not 1 <= a.proposal <= len(lays):
        sys.exit(f"案の番号は1〜{len(lays)}で指定してください。")
    lay = lays[a.proposal - 1]
    if a.color:
        BG_JA.update(BG_COLOR_JA)
    if os.path.exists(a.output) and os.listdir(a.output):
        sys.exit(f"出力先が空ではありません（毎回新しいフォルダにする）: {a.output}")
    os.makedirs(a.output, exist_ok=True)
    W, H = a.canvas
    cfg = {"referenceCanvas": {"width": 2000, "height": 3000}, "basicFrame": {"left": 120, "top": 120, "right": 120, "bottom": 120}, "frameStroke": 10}
    if os.path.exists(a.config):
        cfg.update({k: v for k, v in json.load(open(a.config, encoding="utf-8")).items() if v is not None})
    ref = cfg["referenceCanvas"]
    sx, sy = W / ref["width"], H / ref["height"]
    stroke = cfg["frameStroke"] * min(sx, sy)
    bf = cfg["basicFrame"]
    frame = {"left": bf["left"] * sx / W, "right": 1 - bf["right"] * sx / W, "top": bf["top"] * sy / H, "bottom": 1 - bf["bottom"] * sy / H}
    panels, warns = [], []
    for order, p in enumerate(sorted(lay["panels"], key=lambda p: p["index"]), 1):
        poly = outline(p)
        bleed = bleed_sides(poly)
        xs, ys = [q[0] for q in poly], [q[1] for q in poly]
        for name, v, lim, outside in (("left", min(xs), frame["left"], lambda v, l: v < l - 0.004), ("right", max(xs), frame["right"], lambda v, l: v > l + 0.004),
                                      ("top", min(ys), frame["top"], lambda v, l: v < l - 0.004), ("bottom", max(ys), frame["bottom"], lambda v, l: v > l + 0.004)):
            if name not in bleed and outside(v, lim):
                warns.append(f"コマ{order}の{dict(left='左', right='右', top='上', bottom='下')[name]}の辺が基本枠の外にあるが、ページ端には達していない（端まで伸ばすか、基本枠の内側へ戻す）")
        rec = {"id": f"panel-{order:02d}", "order": order, "polygon": [[round(x * W, 2), round(y * H, 2)] for x, y in poly],
               "bleed": bleed, "frameless": bool(p.get("frameless")), "content": p.get("content", "")}
        for k in ("shot", "camera_height", "background", "characters", "role", "emphasis", "tilt", "cropping", "effects", "overflow", "intensity", "motion",
                  "angle_reason", "framing_reason", "background_reason", "why", "figures", "showpiece", "showpiece_ja"):
            if p.get(k) not in (None, [], "", False):
                rec[k] = p[k]
        panels.append(rec)
    balloons = [{"panel": b.get("panel"), "bbox": [round(b["bbox"][0] * W, 1), round(b["bbox"][1] * H, 1), round(b["bbox"][2] * W, 1), round(b["bbox"][3] * H, 1)],
                 **{k: b[k] for k in ("kind", "style", "speaker", "amount", "id", "who", "text", "group", "no_tail_reason", "typeset_kind") if b.get(k)}} for b in lay.get("balloons", [])]
    out = {"schemaVersion": 1, "source": "manga-enhanced-panel-layout", "title": lay.get("title"), "intent": lay.get("intent_ja"),
           "readingDirection": "番号順（右上から左下へ）", "binding": {"R": "left", "L": "right"}.get(lay.get("side"), "none"), "canvas": {"width": W, "height": H}, "frameStroke": round(stroke, 2),
           "panels": panels, "balloons": balloons, "warnings": warns}
    # The kit's typesetting and page-build scripts (typeset_manga.py, novelai_batch.py, pixai_batch.py) read these three keys,
    # in the shape prepare_page_layout.py writes for a template page.
    tsa = cfg.get("textSafeArea") or {"left": 160, "top": 160, "right": 160, "bottom": 160}
    px = lambda m: {k: round(m[k] * (sx if k in ("left", "right") else sy), 2) for k in ("left", "top", "right", "bottom")}
    out["dimensions"] = {"working": {"width": W, "height": H}}
    out["page"] = {"canvas": {"width": W, "height": H}, "basicFrame": px(bf), "textSafeArea": px(tsa), "frameStroke": round(stroke, 2)}
    out["template"] = {"id": None, "source": "manga-enhanced-panel-layout", "panels": [{"id": p["id"], "order": p["order"], "polygon": p["polygon"], "frameless": p["frameless"]} for p in panels]}
    json.dump(out, open(os.path.join(a.output, "layout.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    write_draft(a.output, balloons, W)

    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">']
    for p in panels:
        if p["frameless"]:
            continue
        poly = p["polygon"]
        on_edge = lambda a, b: any(abs(a[i] - lim) < 0.5 and abs(b[i] - lim) < 0.5 for i, lim in ((0, 0), (0, W), (1, 0), (1, H)))
        keep = [not on_edge(poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly))]
        if all(keep):
            pts = " ".join(f"{x},{y}" for x, y in poly)
            svg.append(f'<polygon id="{p["id"]}" points="{pts}" fill="none" stroke="#000" stroke-width="{stroke:.2f}" stroke-linejoin="miter"/>')
            continue
        # A side that lies on the page edge is a bleed: no frame line is drawn there.
        for i, k in enumerate(keep):
            if k:
                (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % len(poly)]
                svg.append(f'<line class="{p["id"]}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#000" stroke-width="{stroke:.2f}" stroke-linecap="square"/>')
    svg.append("</svg>")
    open(os.path.join(a.output, "frames.svg"), "w", encoding="utf-8", newline="\n").write("\n".join(svg) + "\n")

    from PIL import Image, ImageDraw, ImageFont
    img = Image.new("RGB", (W, H), "white")
    dr = ImageDraw.Draw(img)
    try:
        fnt = ImageFont.truetype("arial.ttf", max(int(min(W, H) * 0.07), 20))
    except OSError:
        try:
            fnt = ImageFont.truetype("DejaVuSans.ttf", max(int(min(W, H) * 0.07), 20))
        except OSError:
            fnt = ImageFont.load_default()
    for p in panels:
        pts = [tuple(q) for q in p["polygon"]]
        dr.polygon(pts, fill=FILLS[(p["order"] - 1) % len(FILLS)])
        if not p["frameless"]:
            dr.line(pts + [pts[0]], fill="black", width=max(int(round(stroke)), 2), joint="curve")
        cx, cy = sum(q[0] for q in pts) / len(pts), sum(q[1] for q in pts) / len(pts)
        t = str(p["order"])
        tw = dr.textlength(t, font=fnt)
        dr.text((cx - tw / 2, cy - fnt.size * 0.6 if hasattr(fnt, "size") else cy), t, fill=(60, 60, 60), font=fnt)
    img.save(os.path.join(a.output, "reference.png"))

    lines = [f"# {lay.get('title') or 'ページ配置'}", "", lay.get("intent_ja") or "", "",
             "| 番号 | 内容 | 距離 | カメラの高さ | 背景の描き方（作画指示にこの文を入れる） | 枠 | 端まで伸ばす辺 | 理由 |", "|---|---|---|---|---|---|---|---|"]
    for p in panels:
        slant = len({round(q[0]) for q in p["polygon"]}) > 2 or len({round(q[1]) for q in p["polygon"]}) > 2
        lines.append(f"| {p['order']} | {p['content']} | {p.get('shot', '')} | {p.get('camera_height', '')} | {BG_JA.get(p.get('background'), '')} "
                     f"| {'斜め' if slant else '枠なし' if p['frameless'] else '四角'} | {', '.join(p['bleed'])} | {p.get('why', '')} |")
    for p in panels:
        if p.get("showpiece"):
            lines += ["", f"コマ{p['order']}は魅せゴマ（読者を引き込むための1枚）: {p.get('showpiece_ja', '')}。このコマは説明より絵の魅力を優先し、"
                      "ページの中で一番ていねいに描く（構図、光、人物の立ち姿や表情、空気感）。文字は最小限にする。"]
    lines += ["", "作画指示には、上の「背景の描き方」をコマごとにそのまま書く。場面全体の説明（場所、天気）を冒頭に書く場合は、"
              "「背景を描かないコマには場所・雨・壁を入れない」と添える。生成後は、背景の有無・枠の形・端まで伸ばす辺もコマごとに照合する。"]
    open(os.path.join(a.output, "panel-notes.md"), "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    print(f"書き出し先: {a.output}（layout.json, frames.svg, reference.png, panel-notes.md）。コマ数 {len(panels)}、寸法 {W}x{H}")
    for w in warns:
        print("警告: " + w)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if usage_log:
        usage_log.record(__file__)
    main()
