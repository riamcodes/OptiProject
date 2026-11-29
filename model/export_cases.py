"""
Step 5a: build the test cases for the evaluation.

Writes model/julia_inputs/cases/:
    cases.csv               one row per case: id, rides, start, month, speed, group
    case_XX_arcs.csv        that case's time-expanded network (same columns as arcs.csv)

Cases (all planned with 2025 waits):
    main         start 9:00 / 11:00 / 13:00  x  {all 10 rides + 10 random sets of 7 rides}
    sensitivity  all 10 rides, 9:00, with a busy month (Feb), a quiet month (Sep),
                 slow walking (3.5 km/h) and fast walking (5.5 km/h)

    python model/export_cases.py
"""

import csv
import os
import random

from data import STUDY_RIDES, load_inputs
from network import build_arcs

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "julia_inputs", "cases")


def make_cases(seed=2026, n_random=10, k=7):
    rng = random.Random(seed)
    sets = [list(STUDY_RIDES)] + [sorted(rng.sample(STUDY_RIDES, k)) for _ in range(n_random)]
    cases = []
    for start in ("9:00", "11:00", "13:00"):
        for rides in sets:
            cases.append(dict(rides=rides, start=start, month="", speed=4.5, group="main"))
    for month in ("Feb", "Sep"):
        cases.append(dict(rides=list(STUDY_RIDES), start="9:00", month=month, speed=4.5, group="sensitivity"))
    for speed in (3.5, 5.5):
        cases.append(dict(rides=list(STUDY_RIDES), start="9:00", month="", speed=speed, group="sensitivity"))
    for n, c in enumerate(cases, 1):
        c["id"] = n
    return cases


def main():
    os.makedirs(OUT, exist_ok=True)
    cases = make_cases()
    with open(os.path.join(OUT, "cases.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "group", "rides", "start", "month", "speed"])
        for c in cases:
            w.writerow([c["id"], c["group"], " ".join(c["rides"]), c["start"], c["month"], c["speed"]])
    for c in cases:
        inp = load_inputs(rides=c["rides"], walk_speed_kmh=c["speed"])
        hh, mm = map(int, c["start"].split(":"))
        arcs, *_ = build_arcs(inp, c["rides"], hh * 60 + mm, 2025, c["month"] or None)
        with open(os.path.join(OUT, f"case_{c['id']:02d}_arcs.csv"), "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["from", "from_slot", "to", "to_slot", "walk_min", "wait_min", "cost_min"])
            for a in arcs:
                w.writerow([a.i, a.s, a.j, a.s2, round(a.walk, 3), round(a.wait, 3), round(a.cost, 3)])
    print(f"Wrote {len(cases)} cases to {OUT}")


if __name__ == "__main__":
    main()
