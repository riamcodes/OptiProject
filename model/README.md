# Model code

Finds the order in which a Magic Kingdom visitor should ride a fixed list of attractions to minimize total walking plus waiting, using wait times that change by hour of day, and tests it against simpler strategies.

## Files

| File | Step | What it does |
|---|---|---|
| `data.py` | 1 | Loads waits (2025, 2026), walking times (incl. from the entrance) and ride durations for the 10 study rides |
| `simulate.py` | 2 | Scores any ride order: walk, wait at that arrival time, ride, repeat; returns walk, wait, finish, and whether it ends before close |
| `benchmarks.py` | 3 | Closest-next-ride, shortest-wait-next, and an exact dynamic program (DP) that finds the true best order |
| `run_baseline.py` | 3 | Quick comparison for one setting |
| `network.py` | 4 | Builds the time-expanded network (5-minute slots; one arc per possible move) |
| `time_expanded.py` | 4 | Integer model + LP relaxation in Python (free HiGHS solver), for testing |
| `export_for_julia.py` | 4 | Writes `julia_inputs/arcs.csv` + `rides.csv` for the Julia/JuMP + Gurobi notebook |
| `step4_skeleton.jl` | 4 | Julia/JuMP + Gurobi version of the integer model |
| `export_cases.py` | 5 | Builds the 37 test cases in `julia_inputs/cases/` |
| `evaluate.py` | 5 | Runs the benchmark evaluation; writes `results/benchmark_results.csv` |

```bash
pip install openpyxl pandas
python model/run_baseline.py --verbose          # one setting
python model/evaluate.py                        # full 37-case evaluation
```

## The integer model (Step 4)

- The day is cut into 5-minute slots. A node is (place, slot); an arc is "leave place i at slot s, walk to ride j, wait, ride, free again at slot s2". Each arc's departure time is fixed, so its wait is known in advance and the model stays linear.
- Variables: one binary per arc. Objective: minimize walk + wait. Constraints: leave the entrance once; at every node, arcs out <= arcs in; every ride entered exactly once.
- No subtour constraints are needed (arcs only move forward in time), and arcs ending after close are never created.
- **Result (10 rides, 9 AM, 2025 waits, Gurobi 13):** proven optimal (gap 0%) in 45 s, 381.4 min walk + wait. The route is the same as the exact DP. LP relaxation 351.2 min, a 7.9% gap.

## Benchmark evaluation (Step 5)

Every strategy chooses its route using **2025** waits; every route is scored on **2026** waits.

- **Optimized:** exact best order for time-varying waits (DP; matches the Gurobi optimum on the base case).
- **Static optimal:** exact best order if each ride's wait were its daily average. It optimizes, but ignores time of day.
- **Closest next:** always walk to the nearest unvisited ride.
- **Shortest queue:** always go to the ride with the shortest predicted wait on arrival.

Cases: 33 main (start 9 AM / 11 AM / 1 PM × all 10 rides + 10 random sets of 7) and 4 sensitivity (all 10 rides at 9 AM: February, September, 3.5 km/h, 5.5 km/h).

| Optimized vs. | Avg. walk + wait saved (2026) | Optimized better in |
|---|---|---|
| Shortest queue | 10.6% (about 32 min) | 33 / 33 |
| Closest next | 4.0% (about 12 min) | 27 / 33 |
| Static optimal | 4.5% (about 13 min) | 23 / 33 |

| Start | vs. closest next | vs. shortest queue | vs. static |
|---|---|---|---|
| 9 AM | 8.3% | 12.7% | 8.8% |
| 11 AM | 2.6% | 9.2% | 2.4% |
| 1 PM | 1.2% | 9.9% | 2.2% |

Sensitivity cases save 12–15% (50–60 min) vs. both simple strategies. Only one route ran past closing (shortest queue, all 10 rides from 1 PM).

## Modeling choices

- Times are minutes after midnight; the park is open 9:00 AM to 10:00 PM.
- Each hourly wait is placed at the half-hour (the 10:00 value is at 10:30), with linear interpolation in between. A month scales a ride's profile by that month's average relative to its yearly average.
- Walking uses the team's OpenStreetMap matrix at 4.5 km/h. Entrance distances (`a-whole-new-route-data/data/walking/entrance_distances.csv`) are OpenStreetMap foot-routing distances (routing.openstreetmap.de, Nov 24, 2026) from the entrance (28.4163, -81.5812).
- Waits are posted waits and hourly averages, not individual days.

## Relation to the team repo (Bolternie/Opti)

Both repos use the same data and the same time-expanded network idea. The team repo adds the extensions (robust plans and buffers, re-planning, app adoption and crowd feedback, non-app behavior) and the planner UI. This folder provides the core model check, the IP vs. LP comparison and the 37-case benchmark. The team repo's earlier benchmark gave the time-aware model a 12-second limit, so it was not proven optimal and reported the static model as better. The results here supersede that comparison.
