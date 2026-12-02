"""Each panel as a vector of what it expresses; a page or a scene as the path those vectors trace.

  python vectors.py build   <layouts.jsonl> <vectors.json>
  python vectors.py axes    <vectors.json>
  python vectors.py nearest <vectors.json> <proposals.json> [--top 3]

A panel becomes eleven numbers between 0 and 1 (DIMS below): how close the camera is, how high it looks
from, how much background is drawn, how large the panel is, how strong the emotion is, and so on. A page
is then a path through that space, and three things follow:

- axes: principal component analysis over all panels finds the directions along which the panels of the
  reference work differ most (devices that move together, e.g. "closer + less background + stronger").
- nearest: the distance between two pages is the dynamic-time-warping distance between their paths (the
  panels are matched in order, so pages with different panel counts can be compared). For each proposal
  the real pages with the most similar path are listed; they are evidence that the flow exists in
  published work, and they can be opened in the library for comparison.
- difference: the distance between two proposals, placed in the distribution of distances between pairs
  of real pages, says whether the proposals really differ or only look different.

Standard library only.
"""
import json
import math
import random
import sys

try:
    import usage_log
except ImportError:  # the log is optional
    usage_log = None

DIMS = ["closeness", "camera height", "background", "panel size", "intensity", "tilt", "people", "talk",
        "slanted frame", "breaks frame", "emphasis"]
SHOT = {"long shot": 0, "full shot": 0.2, "medium shot": 0.4, "bust shot": 0.6, "close-up": 0.8, "extreme close-up": 1}
CAM = {"low": 0, "eye level": 0.5, "high": 0.85, "overhead": 1}
BG = {"none": 0, "tone or effect": 0.2, "partial": 0.6, "full": 1}
TILT = {"slight": 0.5, "strong": 1}


def vec(p, talk, lib):
    """Vector of one panel. p is a library panel (short keys) or a proposal panel (long keys)."""
    g = (lambda short, long: p.get(short)) if lib else (lambda short, long: p.get(long))
    shot = SHOT.get(p.get("shot"))
    if shot is None:
        return None
    fx = g("fx", "effects") or []
    bg = BG.get(g("bg", "background"))
    if bg is None:
        bg = 0 if "blank background" in fx else 0.8
    area = p.get("a") if lib else p["bbox"][2] * p["bbox"][3]
    if lib:
        slanted = 1 if (p.get("fr") == "slanted" or (p.get("fr") is None and p.get("poly"))) else 0
        breaks = 1 if (any(o[0] != "balloon" for o in p.get("ov") or []) or p.get("crop") == "breaks frame") else 0
    else:
        b = p["bbox"]
        slanted = 1 if (p.get("poly") and polygon_area(p["poly"]) < 0.9 * b[2] * b[3]) or p.get("frame") == "slanted" else 0
        breaks = 1 if (p.get("overflow") or p.get("cropping") == "breaks frame") else 0
    return [shot, CAM.get(g("cam", "camera_height"), 0.5), bg, min((area or 0) / 0.4, 1),
            (min(max(num(g("int", "intensity"), 1), 1), 3) - 1) / 2, TILT.get(p.get("tilt"), 0),
            min(num(g("ch", "characters"), 0), 3) / 3,
            min(talk, 3) / 3, slanted, breaks, 1 if g("emph", "emphasis") else 0]


def num(x, default):
    try:
        return float(x)
    except (TypeError, ValueError):
        return default


def polygon_area(poly):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1]))) / 2


def path(rec, lib):
    """Vectors of a page in reading order (panels whose shot is unknown are left out)."""
    pk, ik = ("p", "i") if lib else ("panel", "index")
    talk = {}
    for b in rec.get("balloons") or []:
        talk[b.get(pk)] = talk.get(b.get(pk), 0) + 1
    out = [vec(p, talk.get(p[ik], 0), lib) for p in sorted(rec.get("panels", []), key=lambda p: p[ik])]
    return [v for v in out if v]


def dtw(a, b):
    """Dynamic-time-warping distance between two paths of standardized vectors, per matched step."""
    n, m = len(a), len(b)
    inf = float("inf")
    d = [[inf] * (m + 1) for _ in range(n + 1)]
    d[0][0] = 0
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            c = math.sqrt(sum((x - y) ** 2 for x, y in zip(a[i - 1], b[j - 1])))
            d[i][j] = c + min(d[i - 1][j], d[i][j - 1], d[i - 1][j - 1])
    return d[n][m] / max(n, m)


def pca(rows, k=4, iters=200):
    """Top k principal components by power iteration with deflation. rows are standardized."""
    dim, n = len(rows[0]), len(rows)
    cov = [[sum(r[i] * r[j] for r in rows) / n for j in range(dim)] for i in range(dim)]
    total = sum(cov[i][i] for i in range(dim))
    comps = []
    rng = random.Random(0)
    for _ in range(k):
        v = [rng.random() - 0.5 for _ in range(dim)]
        for _ in range(iters):
            w = [sum(cov[i][j] * v[j] for j in range(dim)) for i in range(dim)]
            norm = math.sqrt(sum(x * x for x in w)) or 1
            v = [x / norm for x in w]
        lam = sum(v[i] * sum(cov[i][j] * v[j] for j in range(dim)) for i in range(dim))
        if max(v, key=abs) < 0:
            v = [-x for x in v]
        comps.append({"share": round(lam / total, 3), "load": [round(x, 3) for x in v]})
        cov = [[cov[i][j] - lam * v[i] * v[j] for j in range(dim)] for i in range(dim)]
    return comps


def standardize(p, mean, sd):
    return [[(x - m) / s for x, m, s in zip(v, mean, sd)] for v in p]


def quantiles(xs):
    xs = sorted(xs)
    return [round(xs[min(len(xs) - 1, int(q * len(xs)))], 3) for q in (0.1, 0.25, 0.5, 0.75, 0.9)]


K = 8
# The types are formed on the dimensions every panel has a value for. Slanted frames, frame breaks, tilt and
# emphasis are rare switches; they would each grab a type of their own, so they are counted separately.
CORE = [0, 1, 2, 3, 4, 6, 7]


def core(v):
    return [v[i] for i in CORE]


def kmeans(rows, k=K, iters=40, seed=0):
    rng = random.Random(seed)
    cents = [list(rng.choice(rows))]
    while len(cents) < k:  # k-means++ start
        d2 = [min(sum((x - y) ** 2 for x, y in zip(r, c)) for c in cents) for r in rows]
        cents.append(list(rng.choices(rows, weights=d2)[0]))
    assign = None
    for _ in range(iters):
        new = [nearest_cent(r, cents) for r in rows]
        if new == assign:
            break
        assign = new
        for j in range(k):
            mem = [r for r, a in zip(rows, assign) if a == j]
            if mem:
                cents[j] = [sum(col) / len(mem) for col in zip(*mem)]
    return cents, assign


def nearest_cent(r, cents):
    return min(range(len(cents)), key=lambda j: sum((x - y) ** 2 for x, y in zip(r, cents[j])))


WORDS = {"closeness": ("close", "wide"), "camera height": ("high angle", "low angle"), "background": ("place drawn", "no place drawn"),
         "panel size": ("large panel", "small panel"), "intensity": ("strong emotion", "calm"), "tilt": ("tilted", None),
         "people": ("several people", "no or one person"), "talk": ("much talk", "silent"), "slanted frame": ("slanted frame", None),
         "breaks frame": ("breaks the frame", None), "emphasis": ("emphasis panel", None)}


def label(cz):
    """Words for the dimensions on which a centroid (in standard deviations) departs most from the average panel."""
    out = []
    for zv, d in sorted(zip(cz, [DIMS[i] for i in CORE]), key=lambda t: -abs(t[0])):
        w = WORDS[d][0 if zv > 0 else 1]
        if abs(zv) >= 0.5 and w and len(out) < 4:
            out.append(w)
    return ", ".join(out) or "average panel"


def part_of(i, n):
    return "single" if n == 1 else "first" if i == 0 else "last" if i == n - 1 else "middle"


def shares(types, k=K):
    return [types.count(j) / max(len(types), 1) for j in range(k)]


def q3(xs):
    xs = sorted(xs)
    return [round(xs[int(q * (len(xs) - 1))], 2) for q in (0.25, 0.5, 0.75)] if xs else [0, 0, 0]


def scene_stats(pages, scenes):
    """Division of panels among the types, by scene role and part of the scene, with the spread between scenes."""
    byid = {pg["id"]: pg for pg in pages}
    alloc, per_scene = {}, {}
    for sc in scenes:
        got = []
        for i, pid in enumerate(sc["pages"]):
            pg = byid.get(pid)
            if not pg:
                continue
            part = part_of(i, sc["len"])
            for role in ("ALL", sc["role"]):
                alloc.setdefault(role, {}).setdefault(part, []).extend(pg["t"])
                alloc[role].setdefault("whole", []).extend(pg["t"])
            got += pg["t"]
        if len(got) >= 8:
            for role in ("ALL", sc["role"]):
                per_scene.setdefault(role, []).append(shares(got))
    out = {}
    for role, parts in alloc.items():
        if len(parts["whole"]) < 100:
            continue
        out[role] = {"parts": {p: {"panels": len(t), "share": [round(x, 3) for x in shares(t)]} for p, t in parts.items()},
                     "scenes": len(per_scene.get(role, [])),
                     "spread": [q3([s[j] for s in per_scene.get(role, [])]) for j in range(K)]}
    return out


def cmd_build(args):
    recs = sorted((json.loads(l) for l in open(args[0], encoding="utf-8") if l.strip()), key=lambda r: r["id"])
    pages = []
    for r in recs:
        p = path(r, True)
        if len(p) >= 2:
            sc = r.get("scene") or {}
            pages.append({"id": r["id"], "role": sc.get("role"), "phase": sc.get("phase"), "tags": r.get("tags") or [],
                          "v": [[round(x, 2) for x in v] for v in p]})
    allv = [v for pg in pages for v in pg["v"]]
    dim = len(DIMS)
    mean = [sum(v[i] for v in allv) / len(allv) for i in range(dim)]
    sd = [math.sqrt(sum((v[i] - mean[i]) ** 2 for v in allv) / len(allv)) or 1 for i in range(dim)]
    z = [standardize(pg["v"], mean, sd) for pg in pages]
    comps = pca([v for p in z for v in p])
    flat = [v for p in z for v in p]
    cents, assign = kmeans([core(v) for v in flat])
    order = sorted(range(K), key=lambda j: -assign.count(j))  # most frequent type first
    rank = {j: n for n, j in enumerate(order)}
    it = iter(assign)
    for pg in pages:
        pg["t"] = [rank[next(it)] for _ in pg["v"]]
    allt = [t for pg in pages for t in pg["t"]]
    types = [{"name": f"T{n + 1}", "label": label(cents[j]), "share": round(allt.count(n) / len(allt), 3),
              "z": [round(x, 2) for x in cents[j]]} for n, j in enumerate(order)]
    trans = [[0] * K for _ in range(K)]
    for pg in pages:
        for t0, t1 in zip(pg["t"], pg["t"][1:]):
            trans[t0][t1] += 1
    distinct = {}
    for pg in pages:
        distinct.setdefault(str(min(len(pg["t"]), 8)), []).append(len(set(pg["t"])))
    scenes = [json.loads(l) for l in open(args[2], encoding="utf-8") if l.strip()] if len(args) > 2 else []
    mix = scene_stats(pages, scenes)
    # Yardsticks: distance between random pairs of real pages, and from each page to its nearest other page.
    rng = random.Random(0)
    pairs = [dtw(*rng.sample(z, 2)) for _ in range(3000)]
    idx = rng.sample(range(len(z)), min(150, len(z)))
    near = [min(dtw(z[i], z[j]) for j in range(len(z)) if j != i) for i in idx]
    data = {"dims": DIMS, "mean": [round(x, 4) for x in mean], "sd": [round(x, 4) for x in sd], "axes": comps,
            "pair_q": quantiles(pairs), "nearest_q": quantiles(near), "types": types, "trans": trans,
            "distinct": {n: q3(v) for n, v in distinct.items()}, "mix": mix, "pages": pages}
    json.dump(data, open(args[1], "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"pages={len(pages)} panels={len(allv)}; distance between two random real pages at 10/25/50/75/90%: {data['pair_q']}; "
          f"to the nearest other page: {data['nearest_q']}")
    show_axes(data)
    show_mix(data, "ALL", None)


def show_mix(data, role, part):
    types = data["types"]
    print("panel types (share of all panels):")
    for t in types:
        print(f"  {t['name']} {t['share']:.0%}  {t['label']}")
    m = data["mix"].get(role)
    if not m:
        print(f"no scene statistics for role {role} (available: {', '.join(data['mix'])})")
        return
    print(f"\nscenes of role {role}: division of panels among the types, in % "
          f"(spread = quartiles between scenes with 8+ panels, {m['scenes']} scenes)")
    print("  part            panels " + " ".join(f"{t['name']:>6}" for t in types))
    for p in ("whole", "single", "first", "middle", "last"):
        if p in m["parts"] and (part in (None, p) or p == "whole"):
            print(f"  {p:<15}{m['parts'][p]['panels']:>7} " + " ".join(f"{100 * x:6.0f}" for x in m["parts"][p]["share"]))
    print("  spread p25-p75         " + " ".join(f"{f'{100 * lo:.0f}-{100 * hi:.0f}':>6}" for lo, _, hi in m["spread"]))
    tr = data["trans"]
    lifts = []
    for a in range(len(types)):
        row = sum(tr[a]) or 1
        for b in range(len(types)):
            if tr[a][b] >= 15:
                lifts.append((tr[a][b] / row / types[b]["share"], a, b, tr[a][b] / row))
    lifts.sort(reverse=True)
    fmt = lambda xs: "; ".join(f"{types[a]['name']}>{types[b]['name']} {p:.0%} (x{l:.1f})" for l, a, b, p in xs)
    print("\nwhat tends to follow what (x = times more often than by chance): " + fmt(lifts[:8]))
    print("rarely follows: " + fmt(lifts[-5:]))
    print("different types on one page (p25/p50/p75), by panel count: " + ", ".join(
        f"{n} panels: {'/'.join(str(int(x)) for x in q)}" for n, q in sorted(data["distinct"].items())))


def cmd_mix(args):
    data = json.load(open(args[0], encoding="utf-8"))
    opt = lambda name: args[args.index(name) + 1] if name in args else None
    role, part = opt("--role") or "ALL", opt("--part")
    files = [a for i, a in enumerate(args) if i > 0 and not a.startswith("--") and not args[i - 1].startswith("--")]
    if not files:
        show_mix(data, role, part)
        return
    d = json.load(open(files[0], encoding="utf-8"))
    lays = d if isinstance(d, list) else d.get("proposals", [d])
    types, mean, sd = data["types"], data["mean"], data["sd"]
    cents = [t["z"] for t in types]
    m = data["mix"].get(role) or data["mix"]["ALL"]
    ref = m["parts"].get(part or "whole", m["parts"]["whole"])["share"]
    print(f"reference: scenes of role {role if role in data['mix'] else 'ALL'}, part {part or 'whole'}: " + ", ".join(
        f"{t['name']} {100 * x:.0f}% ({t['label']})" for t, x in zip(types, ref)))
    zs = []
    for i, lay in enumerate(lays):
        name = lay.get("title", f"proposal {i + 1}")
        raw = path(lay, False)
        if len(raw) < 2:
            continue
        z = standardize(raw, mean, sd)
        zs.append((name, z))
        seq = [nearest_cent(core(v), cents) for v in z]
        n = len(seq)
        dq = data["distinct"].get(str(min(n, 8)), [0, 0, 0])
        missing = [types[j]["name"] for j in range(len(types)) if ref[j] * n >= 1 and j not in seq]
        over = [f"{types[j]['name']} {seq.count(j)}/{n}" for j in sorted(set(seq)) if seq.count(j) / n > max(2 * ref[j], m["spread"][j][2] + 0.15)]
        few = len(set(seq)) < dq[0]
        print(("warn  " if few else "ok    ") + f"{name}: {' > '.join(types[j]['name'] for j in seq)}; {len(set(seq))} different types "
              f"(real pages of {n} panels: p25 {int(dq[0])}, p50 {int(dq[1])}, p75 {int(dq[2])})"
              + ("  -> fewer kinds of panel than three real pages out of four" if few else ""))
        if missing:
            print(f"      expected at least once at this share but absent: {', '.join(missing)}")
        if over:
            print(f"      used far more than the scenes do: {', '.join(over)}")
    # Two proposals for one scene share its content, so they are naturally closer than two unrelated pages.
    # The yardstick is therefore how close a real page is to its most similar other page.
    nq, pq = data["nearest_q"], data["pair_q"]
    for a in range(len(zs)):
        for b in range(a + 1, len(zs)):
            dist = dtw(zs[a][1], zs[b][1])
            print(("warn  " if dist < nq[0] else "ok    ") + f"{zs[a][0]} <-> {zs[b][0]}: distance {dist:.2f} (a real page and its most "
                  f"similar page: p10 {nq[0]}, p50 {nq[2]}; two unrelated real pages: p50 {pq[2]})"
                  + ("  -> the two proposals stage the scene almost alike; change the camera distance, the background or the large panel in one"
                     if dist < nq[0] else ""))


def show_axes(data):
    print("panel mean of each dimension: " + ", ".join(f"{d} {m:.2f}" for d, m in zip(data["dims"], data["mean"])))
    for k, c in enumerate(data["axes"]):
        big = sorted(zip(c["load"], data["dims"]), key=lambda t: -abs(t[0]))[:5]
        print(f"axis {k + 1} ({c['share']:.0%} of the variation): " + ", ".join(f"{'+' if l > 0 else '-'}{d} {abs(l):.2f}" for l, d in big))


def cmd_axes(args):
    show_axes(json.load(open(args[0], encoding="utf-8")))


def where(x, q):
    return "p10-" if x < q[0] else "p10-25" if x < q[1] else "p25-50" if x < q[2] else "p50-75" if x < q[3] else "p75-90" if x < q[4] else "p90+"


def cmd_nearest(args):
    data = json.load(open(args[0], encoding="utf-8"))
    if "pages" not in data:
        sys.exit("this vectors.json carries no per-page vectors (the published skill leaves them out); use the full file built by `vectors.py build`")
    top = int(args[args.index("--top") + 1]) if "--top" in args else 3
    d = json.load(open(args[1], encoding="utf-8"))
    lays = d if isinstance(d, list) else d.get("proposals", [d])
    mean, sd = data["mean"], data["sd"]
    lib = [(pg, standardize(pg["v"], mean, sd)) for pg in data["pages"]]
    zs = []
    for i, lay in enumerate(lays):
        name = lay.get("title", f"proposal {i + 1}")
        raw = path(lay, False)
        if len(raw) < 2:
            continue
        z = standardize(raw, mean, sd)
        zs.append((name, z))
        best = sorted(((dtw(z, lz), pg) for pg, lz in lib), key=lambda t: t[0])[:top]
        print(f"{name}: nearest real pages " + ", ".join(
            f"{pg['id']} ({dist:.2f}{', ' + pg['role'] + '/' + pg['phase'] if pg.get('role') else ''})" for dist, pg in best)
            + f"; nearest is in {where(best[0][0], data['nearest_q'])} of real nearest-page distances {data['nearest_q']}")
        # which dimensions the proposal uses less or more than its nearest real pages
        n = len(raw)
        diffs = []
        for k, dname in enumerate(data["dims"]):
            mine = sum(v[k] for v in raw) / n
            theirs = sum(sum(v[k] for v in pg["v"]) / len(pg["v"]) for _, pg in best) / len(best)
            if abs(mine - theirs) >= 0.15:
                diffs.append(f"{dname} {mine:.2f} vs {theirs:.2f}")
        if diffs:
            print("      differs from them in: " + "; ".join(diffs))


if __name__ == "__main__":
    cmds = {"build": cmd_build, "axes": cmd_axes, "mix": cmd_mix, "nearest": cmd_nearest}
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 3 or sys.argv[1] not in cmds:
        print(__doc__)
        sys.exit(1)
    if usage_log:
        usage_log.record(__file__, command=sys.argv[1])
    cmds[sys.argv[1]](sys.argv[2:])
