"""Check layout proposals before showing them: geometry, vocabulary, and whether the proposals differ.

Usage: python check.py <proposals.json>      (a list of layouts, or {"proposals": [...]})
Prints one line per problem and exits with status 1 if any proposal has an error. Standard library only.
"""
import json
import sys

try:
    import usage_log
except ImportError:  # the log is optional
    usage_log = None

SHOTS = {"extreme close-up", "close-up", "bust shot", "medium shot", "full shot", "long shot"}
ROLES = {"establishing", "dialogue", "reaction", "action", "object", "scenery", "transition", "insert", "climax"}
# optional fields: checked only when present (a depth-1 proposal leaves the staging fields out)
OPTIONAL = {
    "camera_height": {"eye level", "high", "low", "overhead"},
    "facing": {"left", "right", "front", "back", "three-quarter left", "three-quarter right", "up", "down", "mixed", "none"},
    "pose": {"standing", "sitting", "lying", "crouching"},
    "tilt": {"level", "slight", "strong"},
    "placement": {"center", "left", "right", "top", "bottom", "fills panel", "split"},
    "cropping": {"none", "tight", "extreme", "breaks frame"},
    "depth": {"flat", "foreground-background", "deep perspective", "layered"},
    "motion": {"none", "left", "right", "up", "down", "toward reader", "away from reader", "radial"},
    "emotion": {"calm", "tense", "shock", "anger", "sadness", "joy", "fear", "comic", "resolve", "neutral"},
    "intensity": {1, 2, 3},
    "background": {"full", "partial", "tone or effect", "none", "not applicable"},
}
POSES = {"standing", "sitting", "lying", "crouching", "walking", "running", "leaning", "partial"}
LISTS = {
    "effects": {"focus lines", "speed lines", "burst background", "heavy black", "silhouette", "tone gradient",
                "blank background", "sound effect lettering", "dramatic lighting", "symbolic image"},
    "balloon_style": {"normal", "shout", "thought", "narration box", "wavering", "electronic", "none"},
}


def inter(a, b):
    w = min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0])
    h = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
    return max(w, 0) * max(h, 0)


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


def split_by_gutters(panels, axis):
    """Group panels separated by gutters that run across the whole set. axis 1: bands (cut along y); axis 0: columns."""
    spans = sorted(panels, key=lambda p: p["bbox"][axis])
    groups, end = [], None
    for p in spans:
        a, b = p["bbox"][axis], p["bbox"][axis] + p["bbox"][axis + 2]
        if end is None or a >= end - 0.01:  # nothing crosses this line: a gutter
            groups.append([p])
            end = b
        else:
            groups[-1].append(p)
            end = max(end, b)
    return groups


def reading_order(panels, depth=0):
    """Order panels the way a Japanese manga page is read: bands top to bottom; inside a band, columns right to left."""
    if len(panels) <= 1 or depth > 8:
        return list(panels)
    bands = split_by_gutters(panels, 1)
    if len(bands) > 1:
        return [p for g in bands for p in reading_order(g, depth + 1)]
    columns = split_by_gutters(panels, 0)
    if len(columns) > 1:
        return [p for g in reversed(columns) for p in reading_order(g, depth + 1)]
    # interlocking panels with no clean cut: top first, then right first
    return sorted(panels, key=lambda p: (p["bbox"][1], -(p["bbox"][0] + p["bbox"][2])))


def check(lay, name):
    errs, warns = [], []
    panels = lay.get("panels", [])
    if not 1 <= len(panels) <= 9:
        errs.append(f"{len(panels)} panels (expected 1-9)")
    for p in panels:
        x, y, w, h = p["bbox"]
        if min(x, y) < -0.001 or x + w > 1.001 or y + h > 1.001 or w <= 0.04 or h <= 0.04:
            errs.append(f"panel {p['index']}: bbox outside the page or too small {p['bbox']}")
        if p.get("shot") not in SHOTS:
            errs.append(f"panel {p['index']}: unknown shot {p.get('shot')!r}")
        if p.get("role", "dialogue") not in ROLES:
            errs.append(f"panel {p['index']}: unknown role {p.get('role')!r}")
        for key, allowed in OPTIONAL.items():
            if key in p and p[key] not in allowed:
                errs.append(f"panel {p['index']}: unknown {key} {p[key]!r}")
        for key, allowed in LISTS.items():
            for v in p.get(key, []):
                if v not in allowed:
                    errs.append(f"panel {p['index']}: unknown {key} value {v!r}")
        for f in p.get("figures", []):
            if f.get("pose", "standing") not in POSES:
                errs.append(f"panel {p['index']}: unknown figure pose {f.get('pose')!r}")
            if not 0 <= float(f.get("x", 0.5)) <= 1:
                errs.append(f"panel {p['index']}: figure x must be 0-1 (position across the panel), got {f.get('x')!r}")
        if p.get("figures") and len(p["figures"]) != int(p.get("characters", 0) or 0):
            warns.append(f"panel {p['index']}: characters={p.get('characters')} but {len(p['figures'])} figures listed")
    # how much dialogue each panel carries, against its size
    for p in panels:
        mine = [b for b in lay.get("balloons", []) if b.get("panel") == p["index"]]
        area = p["bbox"][2] * p["bbox"][3]
        if area < 0.08 and len(mine) > 2:
            warns.append(f"panel {p['index']}: {len(mine)} balloons in a small panel ({area:.0%} of the page)")
        if area < 0.08 and any(b.get("amount") == "long" for b in mine):
            warns.append(f"panel {p['index']}: a long speech in a small panel ({area:.0%} of the page)")
    for b in lay.get("balloons", []):
        if b.get("text"):
            rows, need, avail = text_fit(b)
            if need > avail:
                warns.append(f"panel {b.get('panel')}: the text ({len(str(b['text']))} characters) needs {need} columns of {rows} characters, the balloon holds {avail}; "
                             "enlarge the balloon, split the line over two balloons or shorten it")
    for p in panels:
        for o in p.get("overflow", []) or []:
            if o.get("what") not in ("character", "object", "sound effect", "effect lines") or o.get("side") not in ("top", "bottom", "left", "right"):
                errs.append(f"panel {p['index']}: overflow needs what (character/object/sound effect/effect lines) and side (top/bottom/left/right), got {o!r}")
    breaks = sum(len(p.get("overflow", []) or []) for p in panels)
    if breaks > 2:
        warns.append(f"{breaks} frame breaks on one page; they lose force beyond two")
    slanted = [p["index"] for p in panels if p.get("poly")]
    if panels and len(slanted) == len(panels) and len(panels) > 3:
        warns.append("every frame is slanted; keep some upright rectangles for contrast")
    if len(panels) >= 4 and all(p.get("background") for p in panels) and not any(p.get("background") in ("none", "tone or effect") for p in panels):
        warns.append("every panel draws the place; in the reference work about half of the panels leave it out (white, tone or effect lines), mostly behind faces and upper bodies")
    missing = [p["index"] for p in panels if "background" in p and not p.get("why")]
    if missing:
        errs.append(f"panels {missing} have no `why`; every panel states the reason for its staging")
    show = [p for p in panels if p.get("showpiece")]
    if (lay.get("sequence") or {}).get("opening") == "new scene" and len(panels) > 1 and not show:
        warns.append("a scene opens on this page but no panel is marked `showpiece`; give the opening a panel whose job is to draw the reader in "
                     "(or say why this scene opens without one)")
    if len(show) > 1:
        warns.append(f"{len(show)} showpiece panels on one page; one is enough")
    for p in show:
        area = p["bbox"][2] * p["bbox"][3]
        mine = [b for b in lay.get("balloons", []) if b.get("panel") == p["index"]]
        if area < 0.22 and len(panels) > 1:
            warns.append(f"panel {p['index']}: a showpiece panel of {area:.0%} of the page is small; give it a quarter of the page or more")
        if len(mine) > 1 or any(b.get("amount") == "long" for b in mine):
            warns.append(f"panel {p['index']}: a showpiece panel carries the picture, not the explanation; at most one short line")
        if not p.get("showpiece_ja"):
            warns.append(f"panel {p['index']}: say in `showpiece_ja` what is attractive about the picture")
    hot = [p["index"] for p in panels if is_hot(p)]
    if slanted and hot and not set(slanted) & set(hot):
        warns.append(f"the slanted frames are panels {slanted}, but the strong or moving panels are {hot}. In the reference work a slanted frame goes with the "
                     "strong panel itself (19% of intensity-3 panels and 41% of panels with speed or focus lines are slanted, 3% of intensity-1 panels): "
                     "let the diagonal cut be an edge of the strong panel")
    if len(panels) > 1:
        n = sum(1 for p in panels if bleeds(p))
        if n == 0:
            warns.append("no panel reaches a page edge; in the reference work 73% of the panels bleed and a page with margins on all four sides is the exception")
        elif n < len(panels) / 3:
            warns.append(f"only {n} of {len(panels)} panels reach a page edge; in the reference work 73% of the panels bleed")
        elif n == len(panels) and len(panels) >= 4:
            warns.append(f"all {n} panels reach a page edge; the reference work does that on about 1 page in 8. Usually one or two panels stay inside the margins "
                         "(the binding-side panel of a middle row, or a small insert; with side \"none\", a quiet panel or a small insert)")
        bind = "left" if lay.get("side", "R") == "R" else "right"  # a right-hand page is bound on its left
        hit = [p["index"] for p in panels if (min(q[0] for q in pts_of(p)) < 0.004 if bind == "left" else max(q[0] for q in pts_of(p)) > 0.996)]
        if hit and lay.get("side") in ("R", "L"):  # side "none": single pages for the web, no binding side
            warns.append(f"panels {hit} reach the binding side ({bind}); the reference work keeps a margin there (27 of 3029 panels reach it)")
    tilted = [p["index"] for p in panels if p.get("tilt") in ("slight", "strong")]
    if len(tilted) > 2:
        warns.append(f"{len(tilted)} tilted panels ({tilted}); tilt loses its force when used on more than two")
    peaks = [p["index"] for p in panels if p.get("intensity") == 3]
    if len(peaks) > 2:
        warns.append(f"{len(peaks)} panels at intensity 3 ({peaks}); a page reads flat when everything is a peak")
    seq = lay.get("sequence") or {}
    if lay.get("side") == "L" and seq and seq.get("turn_hook") in (None, "none", "not applicable"):
        warns.append("left-hand page (a page turn follows) without a turn hook in the last panel")
    for i, a in enumerate(panels):
        for b in panels[i + 1:]:
            if a.get("poly") or b.get("poly"):
                continue  # slanted frames share bounding boxes; not checked here
            ov = inter(a["bbox"], b["bbox"])
            if ov > 0.03 * min(a["bbox"][2] * a["bbox"][3], b["bbox"][2] * b["bbox"][3]):
                errs.append(f"panels {a['index']} and {b['index']} overlap")
    cover = sum(p["bbox"][2] * p["bbox"][3] for p in panels if not p.get("poly"))
    if panels and not any(p.get("poly") for p in panels) and not 0.5 <= cover <= 1.0:
        warns.append(f"panels cover {cover:.0%} of the page (typical: 65-90%)")
    # reading order: cut the page into bands by horizontal gutters (top to bottom); inside a band, cut into
    # columns by vertical gutters (right to left); repeat inside each piece. This handles a tall panel
    # beside two stacked ones (the stacked column is read first when it is on the right).
    order = reading_order(panels)
    if [p["index"] for p in order] != sorted(p["index"] for p in panels):
        warns.append("panel numbers do not follow reading order (top to bottom, right to left): " + " ".join(str(p["index"]) for p in order))
    emph = [p for p in panels if p.get("emphasis")]
    if len(emph) > 2:
        errs.append("more than two emphasis panels")
    if emph and len(panels) > 1:
        areas = sorted((p["bbox"][2] * p["bbox"][3] for p in panels), reverse=True)
        if emph[0]["bbox"][2] * emph[0]["bbox"][3] < areas[min(1, len(areas) - 1)] * 0.8:
            warns.append("the emphasis panel is not among the largest panels (fine only if it stands out another way)")
    ids = {p["index"] for p in panels}
    for b in lay.get("balloons", []):
        if b.get("panel") not in ids:
            errs.append(f"balloon refers to missing panel {b.get('panel')}")
            continue
        pb = next(p for p in panels if p["index"] == b["panel"])["bbox"]
        if inter(b["bbox"], pb) < 0.5 * b["bbox"][2] * b["bbox"][3]:
            errs.append(f"balloon of panel {b['panel']} lies mostly outside that panel")
    for e in errs:
        print(f"ERROR {name}: {e}")
    for w_ in warns:
        print(f"warn  {name}: {w_}")
    return not errs


def is_hot(p):
    """A panel where the reference work tends to slant the frame: top intensity, motion, speed or focus lines."""
    return (p.get("intensity") == 3 or bool(set(p.get("effects") or []) & {"speed lines", "focus lines"})
            or (p.get("motion") not in (None, "none") and (p.get("intensity") or 0) >= 2 and p.get("shot") != "long shot"))


def pts_of(p):
    b = p["bbox"]
    return p.get("poly") or [[b[0], b[1]], [b[0] + b[2], b[1] + b[3]]]


def bleeds(p):
    b = p["bbox"]
    pts = p.get("poly") or [[b[0], b[1]], [b[0] + b[2], b[1] + b[3]]]
    return any(v < 0.004 or v > 0.996 for pt in pts for v in pt)


def signature(lay):
    panels = lay.get("panels", [])
    emph = next((p for p in panels if p.get("emphasis")), None)
    pos = "none" if not emph else ("top" if emph["bbox"][1] + emph["bbox"][3] / 2 < 0.36 else "bottom" if emph["bbox"][1] + emph["bbox"][3] / 2 > 0.64 else "middle")
    return (len(panels), pos, emph.get("shot") if emph else None)


def main():
    data = json.load(open(sys.argv[1], encoding="utf-8"))
    layouts = data if isinstance(data, list) else data.get("proposals", [data])
    ok = all([check(lay, lay.get("title", f"proposal {i + 1}")) for i, lay in enumerate(layouts)])
    sigs = [signature(lay) for lay in layouts]
    for i in range(len(sigs)):
        for j in range(i + 1, len(sigs)):
            if sigs[i] == sigs[j]:
                print(f"warn  proposals {i + 1} and {j + 1} have the same panel count, emphasis position and emphasis shot: make them differ")
    closed = [i + 1 for i, lay in enumerate(layouts) if len(lay.get("panels", [])) > 1 and not any(bleeds(p) for p in lay["panels"])]
    if len(layouts) >= 2 and len(closed) > len(layouts) / 3:
        print(f"ERROR proposals {closed} keep margins on all four sides. At most one proposal in three may do that; extend the outer panels of the "
              "others to the page edge (coordinate 0 or 1). A quiet or closed-in mood is a reason for one such proposal, not for all of them")
        ok = False
    hot_pages = [lay for lay in layouts if sum(1 for p in lay.get("panels", []) if is_hot(p)) >= 1]
    if len(layouts) >= 2 and len(hot_pages) == len(layouts) and not any(p.get("poly") for lay in layouts for p in lay.get("panels", []))             and any(p.get("intensity") == 3 and p.get("motion") not in (None, "none") for lay in layouts for p in lay.get("panels", [])):
        print("warn  no proposal uses a slanted frame although the page has a strong moving panel. In the reference work 21% of the panels of action pages "
              "are slanted; make one proposal that cuts the strong panel and its neighbour with one diagonal, or say why the page stays upright")
    full = [i + 1 for i, lay in enumerate(layouts) if len(lay.get("panels", [])) >= 4 and all(bleeds(p) for p in lay["panels"])]
    if len(layouts) >= 2 and len(full) == len(layouts):
        print(f"ERROR in every proposal all panels reach a page edge. The reference work does that on about 1 page in 8; in at least one proposal "
              "keep one or two panels inside the margins")
        ok = False
    print("OK" if ok else "FAILED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    if usage_log:
        usage_log.record(__file__)
    main()
