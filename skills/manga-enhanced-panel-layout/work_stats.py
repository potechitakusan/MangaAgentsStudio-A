"""Check the adopted pages of a work together: how many panels bleed, slanted frames, panel counts.

  python work_stats.py <layout folder or layout.json> [...]

Give the folders written by export_kit_layout.py (each holds a layout.json), or a parent folder that holds
them (the latest version of each page is used: page-003-v2 replaces page-003-v1), or proposal JSON files
with one adopted layout each. A page-by-page check cannot see drift across pages: every page can pass on
its own while the whole work bleeds on every panel, or on none. This script counts over the whole work and
compares with stretches of eight consecutive pages of the reference work:

- share of panels that reach a page edge: 66% to 82% in nine stretches out of ten (median 74%)
- pages on which every panel reaches an edge: usually 1 in 8, seldom more than 3
- the binding side keeps its margin (27 of 3029 panels reach it)

Prints ERROR lines (the work is outside what the reference work ever does over eight pages; revise pages),
warn lines (outside the usual band; say why or revise) and exits with status 1 when there is an ERROR.
Standard library only.
"""
import glob
import json
import os
import re
import sys

try:
    import usage_log
except ImportError:  # the log is optional
    usage_log = None


INFO = []  # per page: the panel records (background, shot, intensity, ... when the file carries them)
HOT = []  # per page, per panel: is it a strong or moving panel


def load(args):
    files = []
    for a in args:
        if os.path.isdir(a):
            found = [a] if os.path.exists(os.path.join(a, "layout.json")) else sorted(glob.glob(os.path.join(a, "*", "")))
            latest = {}
            for d in found:
                f = os.path.join(d, "layout.json")
                if os.path.exists(f):
                    name = os.path.basename(os.path.normpath(d))
                    m = re.match(r"(.*?)-v(\d+)$", name)
                    key, ver = (m.group(1), int(m.group(2))) if m else (name, 0)
                    if key not in latest or ver > latest[key][0]:
                        latest[key] = (ver, f)
            files += [latest[k][1] for k in sorted(latest)]
        else:
            files.append(a)
    pages = []
    for f in files:
        d = json.load(open(f, encoding="utf-8"))
        if "canvas" in d:  # layout.json from export_kit_layout.py (px)
            w, h = d["canvas"]["width"], d["canvas"]["height"]
            polys = [[[x / w, y / h] for x, y in p["polygon"]] for p in d["panels"]]
        else:
            lay = (d.get("proposals") or [d])[0] if isinstance(d, dict) else d[0]
            polys = []
            for p in lay["panels"]:
                x, y, pw, ph = p["bbox"]
                polys.append(p.get("poly") or [[x, y], [x + pw, y], [x + pw, y + ph], [x, y + ph]])
        src = d["panels"] if "canvas" in d else lay["panels"]
        hot = [p.get("intensity") == 3 or bool(set(p.get("effects") or []) & {"speed lines", "focus lines"}) for p in src]
        HOT.append(hot)
        INFO.append(src)
        pages.append((f, polys))
    return pages


def main():
    pages = load(sys.argv[1:])
    if not pages:
        sys.exit("no layout found")
    edge = lambda poly: any(v < 0.004 or v > 0.996 for pt in poly for v in pt)
    slanted = lambda poly: len({round(pt[0], 3) for pt in poly}) > 2 or len({round(pt[1], 3) for pt in poly}) > 2
    n = sum(len(p) for _, p in pages)
    bleed = sum(1 for _, ps in pages for p in ps if edge(p))
    full = [f for f, ps in pages if len(ps) >= 3 and all(edge(p) for p in ps)]
    none = [f for f, ps in pages if len(ps) >= 2 and not any(edge(p) for p in ps)]
    sl = sum(1 for _, ps in pages for p in ps if slanted(p))
    sl_pages = sum(1 for _, ps in pages if any(slanted(p) for p in ps))
    share = bleed / n
    print(f"pages {len(pages)}, panels {n} ({', '.join(str(len(ps)) for _, ps in pages)} per page)")
    print(f"panels that reach a page edge: {bleed}/{n} = {share:.0%} (reference work over 8 pages: 66%-82%, median 74%)")
    print(f"pages on which every panel reaches an edge: {len(full)}/{len(pages)} (reference: about 1 page in 8); pages with margins on all sides: {len(none)}/{len(pages)} (reference: 1 page in 50)")
    print(f"slanted frames: {sl} panels on {sl_pages} pages (reference: 9% of panels, 1 page in 6; 15% of panels on pages at the peak of a scene)")
    errs, warns = [], []
    hot_n = sum(sum(h) for h in HOT)
    hot_sl = sum(1 for (_, ps), h in zip(pages, HOT) for p, x in zip(ps, h) if x and slanted(p))
    calm_sl = sl - hot_sl
    print(f"strong panels (intensity 3, or speed or focus lines): {hot_n}, of which slanted {hot_sl}; slanted calm panels: {calm_sl} "
          "(reference: 19% of intensity-3 panels, 41% of panels with speed or focus lines, 3% of intensity-1 panels)")
    ps = [p for page in INFO for p in page]
    if sum(1 for p in ps if p.get("background")) >= 0.8 * len(ps) and len(pages) >= 4:
        noplace = lambda p: p.get("background") in ("none", "tone or effect")
        people = [p for p in ps if (p.get("characters") or 0) >= 1 and p.get("shot") in ("medium shot", "bust shot", "close-up")]
        np_share = sum(map(noplace, ps)) / len(ps)
        pe_share = sum(map(noplace, people)) / max(len(people), 1)
        print(f"panels with no place drawn behind the subject: {sum(map(noplace, ps))}/{len(ps)} = {np_share:.0%} (reference over 8 pages: 36%-67%, median 51%); "
              f"among waist-up to close-up panels of people: {sum(map(noplace, people))}/{len(people)} = {pe_share:.0%} (reference: 58%-91%, median 79%)")
        if np_share < 0.25 or np_share > 0.75:
            errs.append(f"{np_share:.0%} of the panels leave the place out; no stretch of the reference work is outside 25%-75%. "
                        + ("Leave the place out behind faces and upper bodies once the scene has shown where it is (white, tone, black or effect lines only)."
                           if np_share < 0.25 else "Draw the place again on some panels so that the reader keeps track of where things are."))
        elif np_share < 0.36 or np_share > 0.67:
            warns.append(f"{np_share:.0%} of the panels leave the place out; the usual band is 36%-67%")
        if len(people) >= 4 and pe_share < 0.5:
            warns.append(f"only {pe_share:.0%} of the waist-up to close-up panels of people leave the place out; in the reference work it is the faces and upper bodies "
                         "that lose their background (79%), not the object close-ups")
        xcu = sum(1 for p in ps if p.get("shot") == "extreme close-up") / len(ps)
        face = sum(1 for p in ps if p.get("shot") in ("close-up", "bust shot") and (p.get("characters") or 0) >= 1) / len(ps)
        print(f"extreme close-ups: {xcu:.0%} (reference 3%-23%, median 11%); close-ups and bust shots of people: {face:.0%} (reference: faces alone are 15%-37% of the panels)")
        if xcu > 0.25:
            warns.append(f"{xcu:.0%} of the panels are extreme close-ups; beyond about a quarter they stop standing out, and faces carry the feeling better than hands and objects")
    if sum(1 for p in ps if p.get("intensity")) >= 0.8 * len(ps) and len(pages) >= 4:
        i1 = sum(1 for p in ps if p.get("intensity") == 1) / len(ps)
        i3 = sum(1 for p in ps if p.get("intensity") == 3) / len(ps)
        mo = sum(1 for p in ps if p.get("motion") not in (None, "none")) / len(ps)
        print(f"intensity 1: {i1:.0%} (reference 8%-62%, median 36%; action pages 21%), intensity 3: {i3:.0%} (reference 3%-35%, median 13%; action pages 26%), "
              f"panels with a motion direction: {mo:.0%} (reference 3%-24%, median 11%; action pages 29%)")
        if i1 > 0.62:
            warns.append(f"{i1:.0%} of the panels are at intensity 1; the work reads flat. Raise the build-up panels to 2 and the contacts and decisions to 3")
        if mo > 0.5:
            warns.append(f"{mo:.0%} of the panels carry a motion direction; mark only the panels in which the movement itself is the subject (reference: 11%, action pages 29%)")
        if mo == 0:
            warns.append("no panel has a motion direction; write `motion` for the panels in which someone or something moves")
    shown = [sum(1 for p in page if p.get("showpiece")) for page in INFO]
    print(f"showpiece panels (panels that draw the reader in): {sum(shown)} on {sum(1 for x in shown if x)} of {len(pages)} pages")
    if len(pages) >= 4 and sum(shown) == 0:
        warns.append("no showpiece panel in the whole work; give the opening of each scene one panel whose job is to draw the reader in")
    if sum(1 for x in shown if x) > max(1, len(pages) // 2):
        warns.append("showpiece panels on more than half of the pages; they are for the openings of scenes (and a peak), not for every page")
    if hot_n >= 5 and hot_sl == 0:
        warns.append(f"none of the {hot_n} strong or moving panels has a slanted frame; in an action or confrontation scene the reference work slants about one such panel in five")
    if calm_sl > hot_sl and sl >= 2:
        warns.append("more calm panels than strong panels are slanted; move the diagonal cuts to the strong panels")
    if len(pages) >= 4:
        if share > 0.90 or share < 0.50:
            errs.append(f"{share:.0%} of the panels reach a page edge; no stretch of the reference work is outside 50%-90%. "
                        + ("Keep one or two panels per page inside the margins (typically the binding-side panel of a middle row, or a small insert panel)."
                           if share > 0.9 else "Extend the outer panels of more pages to the page edge."))
        elif share > 0.85 or share < 0.62:
            warns.append(f"{share:.0%} of the panels reach a page edge; the usual band is 62%-85%")
        if len(full) > 0.4 * len(pages):
            errs.append(f"every panel reaches an edge on {len(full)} of {len(pages)} pages; the reference work does that on about 1 page in 8 and seldom on more than 3 in 8")
        if len(none) > 0.25 * len(pages):
            errs.append(f"{len(none)} of {len(pages)} pages keep margins on all four sides; the reference work does that on 1 page in 50")
    for e in errs:
        print("ERROR " + e)
    for w in warns:
        print("warn  " + w)
    print("OK" if not errs else "FAILED")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    if usage_log:
        usage_log.record(__file__)
    main()
