"""Rhythm of staging across panels: how camera distance, backgrounds and high angles rise and fall.

Averages ("26% of panels have no background") say how much of each device a scene uses, but a page built
from averages comes out flat. This script models the ORDER in which the devices appear, so that a proposal
can be given a wave to follow and can be checked for flatness afterwards.

  python rhythm.py build   <layouts.jsonl> <rhythm.json>
  python rhythm.py show    <rhythm.json> [--tag conversation]
  python rhythm.py suggest <rhythm.json> --panels 6 [--tag conversation] [--pages 2] [--seed 1]
  python rhythm.py score   <rhythm.json> <proposals.json> [--tag conversation]

The model (one per scene tag with enough pages, plus ALL):
- Camera distance is a chain over six levels (long shot .. extreme close-up). The next level depends on the
  current level and on where the panel sits on its page (first / middle / last panel), so "open wide, close
  in, cut back out" is learned as transitions, not as an average.
- Background (drawn / left out) depends on the camera distance and on whether the previous panel had one.
  High angle and large panel depend on the camera distance and the position on the page.
- Contrast = mean absolute change of camera distance between neighbouring panels. Its distribution over the
  real pages gives the yardstick for "flat".
- Spectrum: for runs of consecutive pages, the mean amplitude of each period of the camera-distance wave
  (discrete Fourier transform over 16 panels). The amplitudes are averaged, not the waves, because waves
  that start at different points cancel out when averaged.

`suggest` samples many sequences from the chain, keeps the ones whose likelihood and contrast are typical
of the real pages, and prints three that differ most from each other. `score` places each proposal in the
real distribution and warns when it is flatter than four pages out of five. Standard library only.
"""
import cmath
import collections
import json
import math
import random
import sys

try:
    import usage_log
except ImportError:  # the log is optional
    usage_log = None

SHOTS = ["long shot", "full shot", "medium shot", "bust shot", "close-up", "extreme close-up"]
LV = {s: i for i, s in enumerate(SHOTS)}
MIN_PAGES = 60
RUN = 16  # panels per window for the spectrum


def feats(p, lib=True):
    """(distance level, background drawn 0/1, high angle 0/1, large panel 0/1) or None when the shot is unknown."""
    shot = p.get("shot")
    if shot not in LV:
        return None
    if lib:
        if p.get("bg") in ("none", "tone or effect", "partial", "full"):  # judged on the finished page (intent/)
            bg = 0 if p["bg"] in ("none", "tone or effect") else 1
        else:
            bg = 0 if "blank background" in (p.get("fx") or []) else 1
        high = 1 if p.get("cam") in ("high", "overhead") else 0
        area = p.get("a") or 0
    else:
        bg = 0 if (p.get("background") in ("none", "tone or effect") or "blank background" in (p.get("effects") or [])) else 1
        high = 1 if p.get("camera_height") in ("high", "overhead") else 0
        area = p["bbox"][2] * p["bbox"][3]
    return (LV[shot], bg, high, 1 if area >= 0.22 else 0)


def pos_of(i, n):
    return "first" if i == 0 else "last" if i == n - 1 else "middle"


def contrast(seq):
    return sum(abs(a[0] - b[0]) for a, b in zip(seq, seq[1:])) / max(len(seq) - 1, 1)


def quantiles(xs):
    xs = sorted(xs)
    return [round(xs[min(len(xs) - 1, int(q * len(xs)))], 3) for q in (0.1, 0.2, 0.5, 0.8, 0.9)] if xs else []


def fit(pages):
    """pages: list of (page id, [feats per panel in reading order]) in book order."""
    trans = collections.defaultdict(lambda: [1e-9] * 6)   # (pos, previous level or 'start') -> counts of level
    bgc = collections.defaultdict(lambda: [0.5, 0.5])      # (level, previous bg) -> [left out, drawn]
    hic = collections.defaultdict(lambda: [0.5, 0.5])      # (level, pos) -> [no, high angle]
    bigc = collections.defaultdict(lambda: [0.5, 0.5])     # (level, pos) -> [no, large]
    prev_page, prev_last = None, None
    for pid, seq in pages:
        vol, num = pid.rsplit("_", 1)
        cont = prev_page is not None and prev_page[0] == vol and int(num) - prev_page[1] == 1
        prev = prev_last if cont else None
        for i, f in enumerate(seq):
            pos = pos_of(i, len(seq))
            trans[f"{pos}|{'start' if prev is None else prev[0]}"][f[0]] += 1
            bgc[f"{f[0]}|{'-' if prev is None else prev[1]}"][f[1]] += 1
            hic[f"{f[0]}|{pos}"][f[2]] += 1
            bigc[f"{f[0]}|{pos}"][f[3]] += 1
            prev = f
        prev_page, prev_last = (vol, int(num)), seq[-1] if seq else None
    model = {"trans": dict(trans), "bg": dict(bgc), "high": dict(hic), "big": dict(bigc), "pages": len(pages)}
    model["contrast_q"] = quantiles([contrast(s) for _, s in pages if len(s) >= 3])
    model["loglik_q"] = quantiles([loglik(model, s) for _, s in pages if len(s) >= 3])
    model["share"] = {k: round(sum(f[j] for _, s in pages for f in s) / max(sum(len(s) for _, s in pages), 1), 3)
                      for k, j in (("background drawn", 1), ("high angle", 2), ("large panel", 3))}
    model["level_share"] = [round(sum(1 for _, s in pages for f in s if f[0] == k) / max(sum(len(s) for _, s in pages), 1), 3) for k in range(6)]
    # spectrum over runs of consecutive pages
    runs, cur, last = [], [], None
    for pid, seq in pages:
        vol, num = pid.rsplit("_", 1)
        if last is not None and (last[0] != vol or int(num) - last[1] != 1):
            runs.append(cur)
            cur = []
        cur += [f[0] for f in seq]
        last = (vol, int(num))
    runs.append(cur)
    amps, nwin = [0.0] * (RUN // 2 + 1), 0
    for r in runs:
        for s in range(0, len(r) - RUN + 1, RUN):
            w = r[s:s + RUN]
            m = sum(w) / RUN
            for k in range(1, RUN // 2 + 1):
                amps[k] += abs(sum((w[t] - m) * cmath.exp(-2j * math.pi * k * t / RUN) for t in range(RUN))) * 2 / RUN
            nwin += 1
    model["spectrum"] = {"windows": nwin, "period_panels": [round(RUN / k, 1) for k in range(1, RUN // 2 + 1)],
                         "amplitude": [round(a / max(nwin, 1), 3) for a in amps[1:]]}
    return model


def prob(counts, k):
    return counts[k] / sum(counts)


def loglik(model, seq, pages=1):
    """Mean log-probability per panel of the distance sequence (higher = more like the real pages)."""
    if not seq:
        return 0.0
    per = max(len(seq) // pages, 1)
    ll, prev = 0.0, None
    for i, f in enumerate(seq):
        pos = pos_of(i % per, per)
        c = model["trans"].get(f"{pos}|{'start' if prev is None else prev[0]}") or model["trans"].get(f"{pos}|start") or [1] * 6
        ll += math.log(max(prob(c, f[0]), 1e-4))
        prev = f
    return round(ll / len(seq), 3)


def sample(model, n, pages, rng):
    per = max(n // pages, 1)
    seq, prev = [], None
    for i in range(n):
        pos = pos_of(i % per, per)
        c = model["trans"].get(f"{pos}|{'start' if prev is None else prev[0]}") or model["trans"].get(f"{pos}|start") or [1] * 6
        lv = rng.choices(range(6), weights=c)[0]
        bg = rng.choices((0, 1), weights=model["bg"].get(f"{lv}|{'-' if prev is None else prev[1]}", [1, 1]))[0]
        hi = rng.choices((0, 1), weights=model["high"].get(f"{lv}|{pos}", [9, 1]))[0]
        big = rng.choices((0, 1), weights=model["big"].get(f"{lv}|{pos}", [9, 1]))[0]
        prev = (lv, bg, hi, big)
        seq.append(prev)
    return seq


def pick_model(data, tag):
    return data["models"].get(tag) or data["models"]["ALL"], (tag if tag in data["models"] else "ALL")


def arg(args, name, default=None):
    return args[args.index(name) + 1] if name in args else default


def cmd_build(args):
    recs = [json.loads(l) for l in open(args[0], encoding="utf-8") if l.strip()]
    recs.sort(key=lambda r: r["id"])
    by = collections.defaultdict(list)
    for r in recs:
        seq = [f for f in (feats(p) for p in sorted(r["panels"], key=lambda p: p["i"])) if f]
        sc = r.get("scene") or {}
        extra = [f"{k}:{sc[k]}" for k in ("role", "phase") if sc.get(k)]  # e.g. --tag phase:peak, --tag role:tension
        for t in ["ALL"] + list(r.get("tags") or []) + extra:
            by[t].append((r["id"], seq))
    data = {"levels": SHOTS, "models": {t: fit(pg) for t, pg in by.items() if t == "ALL" or len(pg) >= MIN_PAGES}}
    json.dump(data, open(args[1], "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("models:", ", ".join(f"{t} ({m['pages']} pages)" for t, m in data["models"].items()))


def cmd_show(args):
    data = json.load(open(args[0], encoding="utf-8"))
    m, tag = pick_model(data, arg(args, "--tag", "ALL"))
    print(f"[{tag}] {m['pages']} pages. share: {m['share']}")
    print("distance levels:", ", ".join(f"{s} {v:.0%}" for s, v in zip(SHOTS, m["level_share"])))
    print("contrast (mean step of distance) at 10/20/50/80/90%:", m["contrast_q"])
    print("next distance, given the current one (middle of a page), in %:")
    print("  from \\ to        " + " ".join(f"{s[:7]:>8}" for s in SHOTS))
    for k in range(6):
        c = m["trans"].get(f"middle|{k}")
        if c:
            print(f"  {SHOTS[k]:<17}" + " ".join(f"{100 * prob(c, j):8.0f}" for j in range(6)))
    for pos in ("first", "last"):
        tot = [sum(m["trans"].get(f"{pos}|{k}", [0] * 6)[j] for k in list(range(6)) + ["start"]) for j in range(6)]
        print(f"  {pos} panel of a page: " + ", ".join(f"{s} {100 * t / sum(tot):.0f}%" for s, t in zip(SHOTS, tot)))
    sp = m["spectrum"]
    print(f"wave of camera distance over {RUN} panels ({sp['windows']} windows): period in panels -> mean amplitude in levels")
    print("  " + ", ".join(f"{p}: {a}" for p, a in zip(sp["period_panels"], sp["amplitude"])))


def describe(seq):
    return [{"panel": i + 1, "shot": SHOTS[f[0]], "background": "drawn" if f[1] else "left out",
             "angle": "high" if f[2] else "eye level or low", "size": "large" if f[3] else "normal"} for i, f in enumerate(seq)]


def cmd_suggest(args):
    data = json.load(open(args[0], encoding="utf-8"))
    m, tag = pick_model(data, arg(args, "--tag", "ALL"))
    n, pages = int(arg(args, "--panels", 5)), int(arg(args, "--pages", 1))
    rng = random.Random(int(arg(args, "--seed", 1)))
    cq, lq = m["contrast_q"], m["loglik_q"]
    cands = []
    for _ in range(600):
        s = sample(m, n, pages, rng)
        if cq[1] <= contrast(s) <= cq[4] and loglik(m, s, pages) >= lq[1] and sum(f[3] for f in s) <= max(1, pages * 2):
            cands.append(s)
    if not cands:
        cands = [sample(m, n, pages, rng) for _ in range(20)]
    # three that differ most: greedy farthest-point choice on (distance, background, angle)
    def dist(a, b):
        return sum(abs(x[0] - y[0]) + 2 * (x[1] != y[1]) + 2 * (x[2] != y[2]) for x, y in zip(a, b))
    chosen = [max(cands, key=lambda s: loglik(m, s, pages))]
    while len(chosen) < 3 and len(cands) > len(chosen):
        chosen.append(max((c for c in cands if c not in chosen), key=lambda c: min(dist(c, x) for x in chosen)))
    out = {"model": tag, "pages_in_model": m["pages"], "panels": n, "pages": pages,
           "typical_contrast": {"p20": cq[1], "p50": cq[2], "p80": cq[3]},
           "waves": [{"contrast": round(contrast(s), 2), "sequence": describe(s)} for s in chosen]}
    print(json.dumps(out, ensure_ascii=False, indent=1))


def cmd_score(args):
    data = json.load(open(args[0], encoding="utf-8"))
    m, tag = pick_model(data, arg(args, "--tag", "ALL"))
    d = json.load(open(args[1], encoding="utf-8"))
    lays = d if isinstance(d, list) else d.get("proposals", [d])
    cq = m["contrast_q"]
    for i, lay in enumerate(lays):
        seq = [f for f in (feats(p, lib=False) for p in sorted(lay.get("panels", []), key=lambda p: p["index"])) if f]
        if len(seq) < 3:
            continue
        c = contrast(seq)
        where = "below p10" if c < cq[0] else "below p20" if c < cq[1] else "below the median" if c < cq[2] else "above the median" if c < cq[3] else "above p80"
        nobg, high = sum(1 - f[1] for f in seq), sum(f[2] for f in seq)
        line = (f"{lay.get('title', f'proposal {i + 1}')}: distance wave {' > '.join(SHOTS[f[0]][:5] for f in seq)}; contrast {c:.2f} "
                f"({where}; real pages [{tag}] p20 {cq[1]}, p50 {cq[2]}, p80 {cq[3]}); background left out in {nobg}/{len(seq)}, "
                f"high angle in {high}/{len(seq)} (real share: left out {1 - m['share']['background drawn']:.0%}, high {m['share']['high angle']:.0%})")
        print(("warn  " if c < cq[1] else "ok    ") + line + ("  -> flatter than four real pages out of five: vary the camera distance more" if c < cq[1] else ""))


if __name__ == "__main__":
    cmds = {"build": cmd_build, "show": cmd_show, "suggest": cmd_suggest, "score": cmd_score}
    if len(sys.argv) < 3 or sys.argv[1] not in cmds:
        print(__doc__)
        sys.exit(1)
    if usage_log:
        usage_log.record(__file__, command=sys.argv[1])
    cmds[sys.argv[1]](sys.argv[2:])
