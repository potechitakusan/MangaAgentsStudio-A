"""Pick a few scene plans (examples of how a scene of several pages is divided into pages) for a multi-page request.

The examples are synthetic: drawn at random from the statistics of the reference work, not records of real scenes.

  python pick_scene.py [--role tension] [--pages 3-5] [--n 3] [--seed 1] [--library path]

Prints a JSON list of scene plans: the build of the scene, the job and density of each page, where the peak
sits relative to the page turns and how it is prepared, the handoff at each page break, the relation of the
two pages of a spread, repeats, the arc of the camera distance and the tempo. Scenes of the wanted role and
length come first; when there are too few, scenes of a near length or another role fill the list (their
`match` says which condition they miss). Use them as models for dividing the requested scene into pages,
not as pages to copy. Standard library only.
"""
import argparse
import json
import os
import random

try:
    import usage_log
except ImportError:  # the log is optional
    usage_log = None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--role")
    ap.add_argument("--pages", default="")
    ap.add_argument("--n", type=int, default=3)
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--library", default=None)
    a = ap.parse_args()
    if not a.library:
        here = os.path.dirname(os.path.abspath(__file__))
        cands = [os.path.join(here, "..", "library", "scene_plans.jsonl"), os.path.join("templates", "panel-reference", "scene_plans.json")]
        a.library = next((c for c in cands if os.path.exists(c)), cands[0])
    text = open(a.library, encoding="utf-8").read()
    recs = json.loads(text) if text.lstrip().startswith("[") else [json.loads(l) for l in text.splitlines() if l.strip()]
    lo, hi = 2, 99
    if a.pages:
        parts = a.pages.split("-")
        lo, hi = int(parts[0]), int(parts[-1])
    rng = random.Random(a.seed)
    rng.shuffle(recs)

    def score(r):
        length = 0 if lo <= r["len"] <= hi else min(abs(r["len"] - lo), abs(r["len"] - hi))
        return (length, 0 if (not a.role or r["role"] == a.role) else 1)

    recs.sort(key=score)
    out = []
    for r in recs[:a.n]:
        length, role = score(r)
        r = dict(r)
        r["match"] = "role and length" if not length and not role else "length only" if not length else "role only" if not role else "neither"
        r.pop("pages", None)
        out.append(r)
    print(json.dumps(out, ensure_ascii=False, indent=1))
    if usage_log:
        usage_log.record(__file__, data=a.library, returned=[[r["id"], r["match"]] for r in out])


if __name__ == "__main__":
    import sys
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
