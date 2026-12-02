"""Pick a few reference layouts from library/layouts.jsonl for a scene.

Usage: python pick.py [--tags conversation,confrontation] [--panels 4-6] [--features has_large_panel]
                      [--staging "tilt:strong,focus lines"] [--side L] [--ending hook] [--opening "new scene"]
                      [--n 5] [--seed 123] [--exclude id1,id2] [--library path]

The choice is random on purpose. Left to itself, a language model reaches for the most typical page every
time; drawing by lot from different layout types keeps the proposals from converging. Layouts are grouped
by type (panel count, where the emphasis panel sits, whether frames are slanted) and at most one is taken
from each type. The layouts are synthetic: drawn at random from the statistics of the reference work, not records of
real pages. Prints a JSON list. Standard library only.
"""
import argparse
import json
import os
import random

try:
    import usage_log
except ImportError:  # the log is optional
    usage_log = None


def layout_type(r):
    emph = next((p for p in r["panels"] if p["i"] == r.get("emph")), None)
    if emph is None:
        pos = "none"
    else:
        cy = emph["b"][1] + emph["b"][3] / 2
        pos = "top" if cy < 0.36 else "bottom" if cy > 0.64 else "middle"
    return (r["n"], pos, "slant" if "has_slanted_frames" in r["feat"] else "grid")


def staging_values(r):
    """Everything about how the panels are staged, as a flat set, for --staging matching."""
    vals = set()
    for p in r["panels"]:
        vals.update(p.get("fx", []))
        for key in ("tilt", "crop", "motion", "shot", "cam", "bg"):
            if p.get(key):
                vals.add(f"{key}:{p[key]}")
    return vals


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tags", default="")
    ap.add_argument("--panels", default="")
    ap.add_argument("--features", default="")
    ap.add_argument("--staging", default="", help="e.g. tilt:strong,crop:breaks frame,focus lines,cam:low")
    ap.add_argument("--side", default="", help="R (right-hand page, read first) or L (left-hand page, page turn follows)")
    ap.add_argument("--ending", default="", help="hook / continues / closure / cut to new scene / chapter end")
    ap.add_argument("--opening", default="", help="chapter start / new scene / continues scene / payoff of previous page")
    ap.add_argument("--strict", action="store_true",
                    help="treat --side, --ending and --opening as requirements, not preferences (may return fewer than --n)")
    ap.add_argument("--n", type=int, default=5)
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--exclude", default="")
    ap.add_argument("--library", default=None)
    a = ap.parse_args()
    if not a.library:  # the skill's own folder, or the reference data folder of a manga project made from the production kit
        here = os.path.dirname(os.path.abspath(__file__))
        cands = [os.path.join(here, "..", "library", "layouts.jsonl"), os.path.join("templates", "panel-reference", "layouts.json")]
        a.library = next((c for c in cands if os.path.exists(c)), cands[0])
    text = open(a.library, encoding="utf-8").read()
    records = json.loads(text) if text.lstrip().startswith("[") else [json.loads(line) for line in text.splitlines() if line.strip()]
    exclude = set(filter(None, a.exclude.split(",")))
    pool = [r for r in records if r["id"] not in exclude]
    if a.panels:
        lo, _, hi = a.panels.partition("-")
        lo, hi = int(lo), int(hi or lo)
        narrowed = [r for r in pool if lo <= r["n"] <= hi]
        pool = narrowed or pool
    if a.strict:  # page-turn criteria as hard filters: the scores below only add up, so a high score alone
        # does not guarantee that the side or the ending matches
        pool = [r for r in pool
                if (not a.side or r.get("side") == a.side.upper())
                and (not a.ending or r.get("seq", {}).get("end") == a.ending)
                and (not a.opening or r.get("seq", {}).get("open") == a.opening)]
    tags = set(filter(None, a.tags.split(",")))
    feats = set(filter(None, a.features.split(",")))

    staging = set(filter(None, (s.strip() for s in a.staging.split(","))))
    wanted = bool(tags or feats or staging or a.side or a.ending or a.opening)

    def score(r):
        s = len(tags & set(r["tags"])) * 2 + len(feats & set(r["feat"])) + len(staging & staging_values(r)) * 2
        seq = r.get("seq", {})
        s += 2 if a.side and r.get("side") == a.side.upper() else 0
        s += 2 if a.ending and seq.get("end") == a.ending else 0
        s += 2 if a.opening and seq.get("open") == a.opening else 0
        return s

    rng = random.Random(a.seed)
    best = max((score(r) for r in pool), default=0)
    # keep everything that matches reasonably well, so the draw has room to vary
    cand = [r for r in pool if score(r) >= max(best - 2, 1 if wanted else 0)] or pool
    rng.shuffle(cand)
    picked, seen = [], set()
    for r in cand:  # one per layout type first
        t = layout_type(r)
        if t not in seen:
            picked.append(r)
            seen.add(t)
        if len(picked) >= a.n:
            break
    for r in cand:  # then fill up
        if len(picked) >= a.n:
            break
        if r not in picked:
            picked.append(r)
    if len(picked) < a.n:
        # Narrow criteria can leave only one or two matches. Rather than return too few, relax: take the
        # next-best scoring pages from the whole pool (ties broken by lot), again one per layout type first.
        rest = [r for r in pool if r not in picked]
        rng.shuffle(rest)
        rest.sort(key=score, reverse=True)
        for r in rest:
            if len(picked) >= a.n:
                break
            if layout_type(r) not in seen:
                picked.append(r)
                seen.add(layout_type(r))
        for r in rest:
            if len(picked) >= a.n:
                break
            if r not in picked:
                picked.append(r)
    for r in picked:
        r["match"] = score(r)  # how many of the requested criteria this page met (0 = filler)
    print(json.dumps(picked, ensure_ascii=False, indent=1))
    if usage_log:
        usage_log.record(__file__, data=a.library, returned=[[r["id"], r["match"]] for r in picked])


if __name__ == "__main__":
    main()
