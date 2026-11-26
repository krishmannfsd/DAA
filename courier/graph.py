"""Phase 3 (part 1): Weighted undirected graph + Dijkstra's shortest path."""
import heapq
import math
import random

INF = float("inf")


class Graph:
    """Adjacency-list graph.  Nodes are 0..n-1, node 0 is normally the depot."""

    def __init__(self, n, names=None, coords=None):
        self.n = n
        self.adj = [[] for _ in range(n)]
        self.names = names or [f"N{i}" for i in range(n)]
        self.coords = coords or [(0, 0)] * n
        self.edge_count = 0

    def add_edge(self, u, v, w):
        self.adj[u].append((v, w))
        self.adj[v].append((u, w))
        self.edge_count += 1

    def edges(self):
        for u in range(self.n):
            for v, w in self.adj[u]:
                if u < v:
                    yield u, v, w


def dijkstra(graph, src):
    """Binary-heap Dijkstra.  O((V + E) log V).  Returns (dist, prev)."""
    dist = [INF] * graph.n
    prev = [-1] * graph.n
    dist[src] = 0
    pq = [(0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        for v, w in graph.adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                prev[v] = u
                heapq.heappush(pq, (nd, v))
    return dist, prev


def dijkstra_array(graph, src):
    """Simple array-based Dijkstra, O(V^2) - used only for the runtime comparison."""
    dist = [INF] * graph.n
    prev = [-1] * graph.n
    done = [False] * graph.n
    dist[src] = 0
    for _ in range(graph.n):
        u, best = -1, INF
        for i in range(graph.n):
            if not done[i] and dist[i] < best:
                u, best = i, dist[i]
        if u == -1:
            break
        done[u] = True
        for v, w in graph.adj[u]:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                prev[v] = u
    return dist, prev


def reconstruct_path(prev, src, dst):
    path, cur = [], dst
    while cur != -1:
        path.append(cur)
        if cur == src:
            break
        cur = prev[cur]
    path.reverse()
    return path if path and path[0] == src else []


def random_city_graph(n, seed=1, k_near=3, span=100.0):
    """Random connected road network used for the large dataset and benchmarks."""
    rnd = random.Random(seed)
    coords = [(round(rnd.uniform(0, span), 1), round(rnd.uniform(0, span), 1)) for _ in range(n)]
    g = Graph(n, coords=coords)
    seen = set()

    def link(a, b):
        key = (min(a, b), max(a, b))
        if a == b or key in seen:
            return
        seen.add(key)
        d = math.dist(coords[a], coords[b]) * rnd.uniform(1.0, 1.5)   # road factor
        g.add_edge(a, b, round(d, 1))

    for i in range(1, n):                      # spanning structure -> always connected
        j = min(range(i), key=lambda t: math.dist(coords[i], coords[t]))
        link(i, j)
    for i in range(n):                         # a few near neighbours -> realistic grid
        near = sorted(range(n), key=lambda t: math.dist(coords[i], coords[t]))[1:k_near + 1]
        for j in near:
            link(i, j)
    return g
