"""Phase 4: runtime tests on small and large inputs -> charts + CSV in outputs/.

Usage: python benchmark.py
"""
import csv, json, os, random, time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from courier.models import Parcel
from courier.sorting import ALGORITHMS
from courier.knapsack import knapsack_dp, knapsack_greedy
from courier.graph import random_city_graph, dijkstra, dijkstra_array
from courier.tsp import build_distance_matrix, nearest_neighbor, two_opt, tour_length, brute_force_tsp
from courier.planner import load_dataset, plan_deliveries

OUT = "outputs"
os.makedirs(OUT, exist_ok=True)


def best_of(fn, repeat=3):
    best = float("inf")
    for _ in range(repeat):
        t0 = time.perf_counter(); fn(); best = min(best, time.perf_counter() - t0)
    return best * 1000  # ms


def rand_parcels(n, nodes=50, seed=5):
    r = random.Random(seed)
    return [Parcel(f"P{i}", r.randint(1, nodes - 1), r.randint(2, 25), r.choice([1, 2, 3]),
                   r.randint(2, 48), r.randint(50, 300)) for i in range(n)]


rows = []   # (experiment, algorithm, input size, ms)


def record(exp, algo, size, ms):
    rows.append((exp, algo, size, round(ms, 4)))


# ---- 1. sorting
sizes = [100, 500, 1000, 2000, 5000]
for n in sizes:
    ps = rand_parcels(n)
    for name, fn in ALGORITHMS.items():
        if name == "Insertion Sort" and n > 2000:
            continue
        record("sorting", name, n, best_of(lambda: fn(ps, key=lambda p: p.sort_key)))

# ---- 2. knapsack  (capacity 500 kg)
W = 500
for n in [10, 50, 100, 250, 500, 1000]:
    ps = rand_parcels(n)
    wts, vals = [p.weight for p in ps], [p.value for p in ps]
    record("knapsack", "DP (optimal)", n, best_of(lambda: knapsack_dp(wts, vals, W), 2))
    record("knapsack", "Greedy (approx)", n, best_of(lambda: knapsack_greedy(wts, vals, W)))
    if n in (10, 50, 100, 250, 500, 1000):
        opt = knapsack_dp(wts, vals, W).total_value
        gr = knapsack_greedy(wts, vals, W)[1]
        record("knapsack_quality", "Greedy/DP value %", n, 100.0 * gr / opt)

# ---- 3. dijkstra
for v in [50, 100, 200, 500, 1000, 2000]:
    g = random_city_graph(v, seed=3)
    record("dijkstra", "Binary heap  O((V+E)logV)", v, best_of(lambda: dijkstra(g, 0)))
    if v <= 1000:
        record("dijkstra", "Array  O(V^2)", v, best_of(lambda: dijkstra_array(g, 0), 2))

# ---- 4. TSP (graph of 1000 nodes, k stops)
g = random_city_graph(1000, seed=4)
for k in [10, 25, 50, 100, 200]:
    r = random.Random(k)
    nodes = [0] + r.sample(range(1, 1000), k)
    t_mat = best_of(lambda: build_distance_matrix(g, nodes), 3)
    mat, _ = build_distance_matrix(g, nodes)
    record("tsp", "Dijkstra matrix (k runs)", k, t_mat)
    record("tsp", "Nearest Neighbour", k, best_of(lambda: nearest_neighbor(mat)))
    nn = nearest_neighbor(mat)
    if k <= 100:
        record("tsp", "NN + 2-opt", k, best_of(lambda: two_opt(nn, mat), 1))
    record("tsp_len", "NN", k, tour_length(nn, mat))
    if k <= 100:
        record("tsp_len", "NN + 2-opt", k, tour_length(two_opt(nn, mat), mat))

# ---- 5. approximation quality of Nearest Neighbour vs exact optimum (k = 8 stops incl. depot)
ratios = []
for s in range(30):
    gg = random_city_graph(40, seed=100 + s)
    nodes = random.Random(s).sample(range(40), 8)
    mat, _ = build_distance_matrix(gg, nodes)
    nn_len = tour_length(nearest_neighbor(mat), mat)
    ratios.append(nn_len / brute_force_tsp(mat)[1])
record("tsp_ratio", "avg NN/optimal", 8, sum(ratios) / len(ratios))
record("tsp_ratio", "max NN/optimal", 8, max(ratios))

# ---- 6. whole pipeline on both sample datasets
for path in ["data/small_dataset.json", "data/large_dataset.json"]:
    g2, ps2, cfg = load_dataset(path)
    t = {}
    plan_deliveries(g2, ps2, cfg["capacity"], cfg["depot"], use_two_opt=True, timer=t)
    for k, v in t.items():
        record("pipeline_" + ("small" if "small" in path else "large"), k, len(ps2), v * 1000)

with open(f"{OUT}/benchmark_results.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["experiment", "algorithm", "size", "value_ms_or_metric"]); w.writerows(rows)


def series(exp):
    d = {}
    for e, a, s, v in rows:
        if e == exp:
            d.setdefault(a, ([], []))
            d[a][0].append(s); d[a][1].append(v)
    return d


def line_chart(exp, title, xlabel, fname, logy=True, logx=False, ylabel="Runtime (ms)"):
    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    for a, (xs, ys) in series(exp).items():
        ax.plot(xs, ys, marker="o", label=a)
    if logy: ax.set_yscale("log")
    if logx: ax.set_xscale("log")
    ax.set_title(title); ax.set_xlabel(xlabel); ax.set_ylabel(ylabel)
    ax.grid(alpha=.3, which="both"); ax.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(f"{OUT}/{fname}", dpi=150); plt.close(fig)


line_chart("sorting", "Sorting runtime vs number of parcels", "Number of parcels (n)", "chart_sorting.png")
line_chart("knapsack", "0/1 Knapsack runtime (capacity = 500 kg)", "Number of candidate parcels (n)", "chart_knapsack.png")
line_chart("dijkstra", "Dijkstra runtime: heap vs array", "Number of nodes (V)", "chart_dijkstra.png")
line_chart("tsp", "TSP route-building runtime vs stops", "Number of stops (k)", "chart_tsp.png")

# pipeline breakdown (bar)
fig, axes = plt.subplots(1, 2, figsize=(10, 4))
for ax, key, title in zip(axes, ["pipeline_small", "pipeline_large"], ["Small dataset (12 parcels)", "Large dataset (80 parcels)"]):
    d = series(key); labels = list(d); vals = [d[k][1][0] for k in labels]
    ax.barh([l.split(". ")[1] for l in labels][::-1], vals[::-1], color=["#1f77b4", "#2ca02c", "#ff7f0e", "#d62728"][::-1])
    for i, v in enumerate(vals[::-1]): ax.text(v, i, f" {v:.2f}", va="center", fontsize=8)
    ax.set_title(title); ax.set_xlabel("Total runtime (ms)")
fig.suptitle("Runtime of major pipeline steps"); fig.tight_layout(); fig.savefig(f"{OUT}/chart_pipeline.png", dpi=150); plt.close(fig)

# route quality chart
fig, ax = plt.subplots(figsize=(7, 4.2))
for a, (xs, ys) in series("tsp_len").items():
    ax.plot(xs, ys, marker="s", label=a)
ax.set_title("Route length: Nearest Neighbour vs NN + 2-opt"); ax.set_xlabel("Number of stops (k)"); ax.set_ylabel("Tour length (km)")
ax.grid(alpha=.3); ax.legend(); fig.tight_layout(); fig.savefig(f"{OUT}/chart_route_quality.png", dpi=150); plt.close(fig)

# --- text summary printed to console
print("Benchmark finished - rows:", len(rows))
for exp in ["sorting", "knapsack", "dijkstra", "tsp"]:
    print(f"\n[{exp}]")
    for a, (xs, ys) in series(exp).items():
        print(f"  {a:<28}", "  ".join(f"{x}:{y:.2f}" for x, y in zip(xs, ys)))
print("\n[knapsack greedy/DP value %]", [(s, round(v, 1)) for s, v in zip(*series('knapsack_quality')['Greedy/DP value %'])])
print("[NN/optimal ratio, k=8, 30 graphs]", {a: round(v[1][0], 3) for a, v in series('tsp_ratio').items()})
print("[tour length NN vs 2opt]", {a: [round(x, 1) for x in v[1]] for a, v in series('tsp_len').items()})
