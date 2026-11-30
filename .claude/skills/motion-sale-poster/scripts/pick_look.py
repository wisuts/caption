"""Pick a look that differs from the previous clip(s) but stays inside the brand theme.

Usage:  python pick_look.py                 -> prints a look JSON (paste into the spec as "look")
        python pick_look.py --log "<clip name>" --look '<json>'   -> records a delivered clip in looks_log.json
Rule: every dimension changes from the last clip when it has another option; when a dimension has 3+ options,
the value used least recently is chosen. Logo, fonts, near-black background, glass boxes and the dock layout never change.
"""
import argparse, json, os, datetime

SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OPTS = json.load(open(os.path.join(SK, "config.json")))["looks"]
LOG = os.path.join(SK, "looks_log.json")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--log")
    ap.add_argument("--look")
    a = ap.parse_args()
    log = json.load(open(LOG)) if os.path.exists(LOG) else []
    if a.log:
        log.append({"clip": a.log, "date": datetime.date.today().isoformat(), "look": json.loads(a.look)})
        json.dump(log, open(LOG, "w"), ensure_ascii=False, indent=1)
        print("logged", a.log)
        return
    look = {}
    for dim, vals in OPTS.items():
        if dim.startswith("_"):
            continue
        vals = list(vals)
        used = [e["look"].get(dim) for e in log]
        last_seen = {v: max([i for i, u in enumerate(used) if u == v], default=-1) for v in vals}
        look[dim] = min(vals, key=lambda v: (last_seen[v], vals.index(v)))
    print(json.dumps(look, ensure_ascii=False))


if __name__ == "__main__":
    main()
