"""Phase 3 (part 2): TSP route planning - Nearest Neighbour approximation (+ 2-opt)."""
from itertools import permutations
from .graph import dijkstra, reconstruct_path


def build_distance_matrix(graph, nodes):
    """Run Dijkstra from each required node -> shortest-path distance matrix + predecessor maps."""
    k = len(nodes)
    mat = [[0.0] * k for _ in range(k)]
    prevs = {}
    for a, src in enumerate(nodes):
        dist, prev = dijkstra(graph, src)
        prevs[src] = prev
        for b, dst in enumerate(nodes):
            mat[a][b] = dist[dst]
    return mat, prevs


def tour_length(tour, mat):
    """Length of the closed tour (returns to its first node)."""
    return sum(mat[tour[i]][tour[(i + 1) % len(tour)]] for i in range(len(tour)))


def nearest_neighbor(mat, start=0):
    """Greedy TSP heuristic, O(k^2).  Always visits the closest unvisited stop next."""
    k = len(mat)
    unvisited = set(range(k)) - {start}
    tour, cur = [start], start
    while unvisited:
        nxt = min(unvisited, key=lambda j: mat[cur][j])
        tour.append(nxt)
        unvisited.remove(nxt)
        cur = nxt
    return tour


def two_opt(tour, mat, max_rounds=50):
    """Optional improvement: repeatedly reverse segments while the tour gets shorter."""
    tour = tour[:]
    n = len(tour)
    for _ in range(max_rounds):
        improved = False
        for i in range(1, n - 1):
            for j in range(i + 1, n):
                a, b, c, d = tour[i - 1], tour[i], tour[j], tour[(j + 1) % n]
                if mat[a][c] + mat[b][d] < mat[a][b] + mat[c][d] - 1e-9:
                    tour[i:j + 1] = reversed(tour[i:j + 1])
                    improved = True
        if not improved:
            break
    return tour


def brute_force_tsp(mat):
    """Exact optimum by trying every permutation - only for k <= 9 (testing)."""
    k = len(mat)
    best, best_t = float("inf"), None
    for perm in permutations(range(1, k)):
        t = [0, *perm]
        L = tour_length(t, mat)
        if L < best:
            best, best_t = L, t
    return best_t, best


def expand_route(order_nodes, prevs):
    """Replace each hop of the TSP order by the actual Dijkstra shortest path."""
    full = [order_nodes[0]]
    for a, b in zip(order_nodes, order_nodes[1:] + order_nodes[:1]):
        seg = reconstruct_path(prevs[a], a, b)
        full.extend(seg[1:])
    return full
