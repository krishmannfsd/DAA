# Smart Courier Planner - DAA Capstone Project

**Name:** Krish Mann | **Roll No.:** 2501350054 | **Course:** B.Tech CSE (FSD) | **Section:** B | **Subject:** Design and Analysis of Algorithms

A prototype courier-planning system that integrates four algorithm families:

| Step | Problem | Algorithm | Complexity |
|------|---------|-----------|------------|
| 1 | Prioritise parcels | Merge Sort (stable) on (priority, deadline, -fee) | O(n log n) |
| 2 | Choose parcels for one trip | 0/1 Knapsack - Dynamic Programming | O(n*W) |
| 3 | Shortest road paths | Dijkstra (binary heap) | O((V+E) log V) |
| 4 | Order of stops | Nearest-Neighbour TSP approximation (+ optional 2-opt) | O(k^2) |

## Project structure
```
courier_planner/
  main.py                 # end-to-end demo (CLI)
  benchmark.py            # runtime tests + charts (Phase 4)
  courier/
    models.py             # Parcel, Trip
    sorting.py            # merge / quick / heap / insertion sort
    knapsack.py           # DP knapsack, greedy, brute force (testing)
    graph.py              # Graph, Dijkstra (heap + array), random city generator
    tsp.py                # distance matrix, nearest neighbour, 2-opt, brute force
    planner.py            # integration: multi-trip planning + ETA check
    visualize.py          # route map, DP heat-map, console screenshots
  data/                   # small_dataset.json, large_dataset.json, small_parcels.csv, generator
  tests/test_all.py       # 11 unit tests (correctness evidence)
  outputs/                # charts, JSON results, console logs
  screenshots/            # console output captures
```

## How to run (Python 3.9+)
```bash
pip install -r requirements.txt
python main.py                                           # small dataset
python main.py --dataset data/large_dataset.json --two-opt --save
python benchmark.py                                      # runtime charts -> outputs/
python -m unittest discover -s tests -v                  # correctness tests
python data/generate_datasets.py                         # regenerate datasets
```
Options for `main.py`: `--capacity KG`, `--two-opt`, `--save`, `--tag NAME`.

## Dataset format (JSON)
`nodes` (id, name, x, y), `edges` ([u, v, km]), `parcels` (pid, dest, weight, priority 1-3, deadline hours, fee), plus `capacity`, `depot`, `speed_kmph`.
Distances in the sample data are illustrative, not real road distances.
