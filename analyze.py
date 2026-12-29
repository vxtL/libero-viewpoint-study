"""Recompute the paired contrasts using only the Python standard library."""
from pathlib import Path
from math import comb
import csv
import json

ROOT = Path(__file__).resolve().parent
ANGLES = {"yaw": (-10, -6, -3, 3, 6, 10), "orbit": (-20, -10, 10, 20)}
FILTERS = ("all", "target", "both")


def read(round_id):
    table = {}
    with (ROOT / f"data/round{round_id}.csv").open() as stream:
        for row in csv.DictReader(stream):
            x = {k: v if k in ("family", "target_class", "plate_class") else int(v)
                 for k, v in row.items()}
            t, i, f, a = key = tuple(x[k] for k in ("task", "state", "family", "angle"))
            if key in table or x["seed"] != 7 + 100*t + i or x["success"] not in (0, 1):
                raise ValueError(key)
            if not 1 <= x["steps"] <= 220 or x["queries"] != (x["steps"] + 7)//8:
                raise ValueError(key)
            if round_id == 2:
                for obj in ("target", "plate"):
                    label, flag = x[obj+"_class"], x[obj+"_clear"]
                    if label not in ("A", "B", "C") or flag not in (0, 1) or (flag and label != "A"):
                        raise ValueError(key)
            table[key] = x
    return table


def load():
    pilot, main = read(1), read(2)
    expected = {(t,i,"yaw",a) for t in range(3) for i in range(10) for a in (0,3,6,10)}
    design = {(t,i,f,a) for f, angles in ANGLES.items() for t in range(10)
              for i in range(20 if f == "yaw" else 10)
              for a in (angles + (0,) if f == "yaw" else angles)}
    if set(pilot) != expected or set(main) != design:
        raise ValueError("Missing or unexpected conditions")
    for key, row in pilot.items():
        if any(main[key][k] != v for k, v in row.items()):
            raise ValueError(f"Replay disagreement at {key}")
    print(f"Pilot: {sum(x['success'] for x in pilot.values())}/120. All 120 replay checks passed.")
    print(f"Expanded run: {sum(x['success'] for x in main.values())}/1800.")
    return main


def contrast(main, family, angle, subset, omit=None):
    outcomes = []
    for (t, i, f, a), trial in main.items():
        if t == omit or f != family or a != angle:
            continue
        control = main[t, i, "yaw", 0]
        objects = {"all": (), "target": ("target",), "both": ("target", "plate")}[subset]
        if any(not x[obj+"_clear"] for x in (control, trial) for obj in objects):
            continue
        outcomes.append((control["success"], trial["success"], trial["target_class"]))
    n = len(outcomes)
    base = sum(x for x, _, _ in outcomes)
    end = sum(y for _, y, _ in outcomes)
    lost = sum(x > y for x, y, _ in outcomes)
    gained = sum(y > x for x, y, _ in outcomes)
    off = sum(x > y and c == "C" for x, y, c in outcomes)
    # Exact two-sided McNemar. No discordance gives p=1. Empty strata are missing.
    m = lost + gained
    p = min(1., 2 * sum(comb(m, j) for j in range(min(lost, gained)+1)) / 2**m)
    return dict(family=family, angle=angle, subset=subset, n=n, baseline=base, success=end,
                lost=lost, gained=gained, lost_outside=off,
                delta_pp=100*(end-base)/n if n else None, p=p if n else None)


def analyze(main):
    rows = [contrast(main, f, a, subset) for f in ANGLES for a in ANGLES[f] for subset in FILTERS]
    # Retain all 30 planned slots in the family, including unsupported contrasts.
    prev = 0
    for rank, row in enumerate(sorted(rows, key=lambda r: r["p"] if r["n"] else 2)):
        if row["n"]:
            prev = max(prev, min(1., (len(rows)-rank)*row["p"]))
        row["holm"] = prev if row["n"] else None
    for row in rows:
        row["without"] = [contrast(main, row["family"], row["angle"], row["subset"], t)
                          for t in range(10)]
    return rows


def render(rows):
    fields = [k for k in rows[0] if k != "without"]
    with (ROOT / "contrasts.csv").open("w", newline="") as out:
        writer = csv.DictWriter(out, fields, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    template = (ROOT / "template.html").read_text(encoding="utf-8")
    (ROOT / "report.html").write_text(template.replace("/*DATA*/", json.dumps(rows)), encoding="utf-8")


if __name__ == "__main__":
    result = analyze(load())
    for r in result:
        if r["subset"] == "all":
            print(f"{r['family']:6} {r['angle']:+3}°   {r['baseline']} → {r['success']} of {r['n']}"
                  f"   {r['delta_pp']:+5.1f} pp    Holm p={r['holm']:.4f}")
    print(f"{sum(r['n']>0 for r in result)} of {len(result)} comparisons estimable.")
    render(result)
