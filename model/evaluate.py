"""
Step 5: benchmark evaluation over the 37 test cases (model/julia_inputs/cases/cases.csv).

For every case, four routes are chosen using 2025 waits only:
    Optimized        exact best order for time-varying waits (dynamic program; on the base
                     case it gives the same route as the Gurobi integer optimum)
    Static optimal   exact best order if each ride's wait were its daily average
                     (optimizes, but ignores time-of-day changes)
    Closest next     always walk to the nearest unvisited ride
    Shortest queue   always go to the ride with the shortest predicted wait on arrival
Each route is then scored on 2025 and on 2026 waits (same month / speed / start).

    python model/evaluate.py      ->  model/results/benchmark_results.csv + summary printout
"""

import copy
import csv
import os
import statistics as st

from benchmarks import closest_next, exact_dp, shortest_wait
from data import load_inputs
from simulate import simulate

HERE = os.path.dirname(os.path.abspath(__file__))
CASES = os.path.join(HERE, "julia_inputs", "cases", "cases.csv")
OUT = os.path.join(HERE, "results")


def static_inputs(inp):
    """Same inputs, but every ride's 2025 hourly wait replaced by its 9 AM-9 PM average."""
    s = copy.deepcopy(inp)
    for (code, year), tab in inp.waits.items():
        if year != 2025:
            continue
        hourly = tab["hourly"]
        if not any(h in hourly for h in range(9, 22)):
            continue  # ride with no data that year (not in the study set)
        mean = st.mean(hourly[h] for h in range(9, 22) if h in hourly)
        s.waits[(code, year)] = {"hourly": {h: mean for h in hourly}, "monthly": tab["monthly"]}
    return s


def main():
    os.makedirs(OUT, exist_ok=True)
    with open(CASES) as fh:
        cases = list(csv.DictReader(fh))
    rows = []
    for c in cases:
        rides = c["rides"].split()
        hh, mm = map(int, c["start"].split(":"))
        start = hh * 60 + mm
        month = c["month"] or None
        inp = load_inputs(rides=rides, walk_speed_kmh=float(c["speed"]))
        stat = static_inputs(inp)
        routes = {
            "Optimized": exact_dp(inp, rides, start, 2025, month),
            "Static optimal": exact_dp(stat, rides, start, 2025, month),
            "Closest next": closest_next(inp, rides, start, 2025, month),
            "Shortest queue": shortest_wait(inp, rides, start, 2025, month),
        }
        for method, order in routes.items():
            for year in (2025, 2026):
                r = simulate(inp, order, start, year, month)
                rows.append(dict(case=int(c["id"]), group=c["group"], n_rides=len(rides),
                                 start=c["start"], month=c["month"] or "all", speed=c["speed"],
                                 method=method, scored_on=year, walk=round(r.walk, 2),
                                 wait=round(r.wait, 2), walk_plus_wait=round(r.walk_plus_wait, 2),
                                 finish=round(r.finish, 1), feasible=r.feasible,
                                 order=" ".join(order)))
    path = os.path.join(OUT, "benchmark_results.csv")
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {len(rows)} rows to {path}\n")

    # Summary: % walk+wait saved by Optimized vs each method, per case, scored on 2026
    def val(case, method, year):
        return next(r["walk_plus_wait"] for r in rows
                    if r["case"] == case and r["method"] == method and r["scored_on"] == year)
    ids = sorted({r["case"] for r in rows})
    for group in ("main", "sensitivity"):
        print(f"== {group} cases, scored on 2026 (2025 in brackets) ==")
        gids = [i for i in ids if next(r["group"] for r in rows if r["case"] == i) == group]
        for m in ("Closest next", "Shortest queue", "Static optimal"):
            for year in (2026, 2025):
                sav = [100 * (val(i, m, year) - val(i, "Optimized", year)) / val(i, m, year) for i in gids]
                mins = [val(i, m, year) - val(i, "Optimized", year) for i in gids]
                wins = sum(s > 0.05 for s in sav)
                if year == 2026:
                    line = (f"  vs {m:<15} mean {st.mean(sav):5.1f}% ({st.mean(mins):5.1f} min), "
                            f"range {min(sav):5.1f} to {max(sav):5.1f}%, optimized better in {wins}/{len(gids)}")
                else:
                    line += f"  [2025: {st.mean(sav):4.1f}%]"
            print(line)
        print()


if __name__ == "__main__":
    main()
