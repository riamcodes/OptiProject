# A Whole New Route

Optimizing the order of attractions for a day at Walt Disney World's Magic Kingdom, to minimize time spent waiting in lines and walking.

MIT 15.C57 Optimization, Fall 2026 · Yue Yu, Jenny Yu, Ria Mukherji

| Folder | Contents |
|---|---|
| [`a-whole-new-route-data/`](a-whole-new-route-data/) | Data: hourly and monthly wait times (Wartezeiten.APP, 2025–2026), walking distances (OpenStreetMap), ride durations (TouringPlans), the scraping script and data READMEs |
| [`model/`](model/) | Model code: data loading, route scoring, benchmarks, the time-expanded integer model (Python and Julia/JuMP + Gurobi), and the 37-case benchmark evaluation with results |

Main results (details in [`model/README.md`](model/README.md)):

- The integer model finds the proven-optimal route for 10 rides in 45 s with Gurobi. Its LP relaxation is within 7.9% of the optimum.
- Planned with 2025 waits and tested on 2026, the optimized route saves on average 10.6% of walking + waiting vs. going to the shortest line, 4.0% vs. going to the nearest ride, and 4.5% vs. an optimizer that ignores time-of-day changes. The savings are largest for a 9 AM start (8–13%).

The team's extended version (robust plans, re-planning, app adoption, planner UI) is in a separate repo.
