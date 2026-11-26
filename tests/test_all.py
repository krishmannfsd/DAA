"""Correctness evidence - run:  python -m unittest discover -s tests -v"""
import os, random, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from courier.sorting import ALGORITHMS, sort_parcels
from courier.knapsack import knapsack_dp, knapsack_bruteforce
from courier.graph import Graph, dijkstra, dijkstra_array, reconstruct_path, random_city_graph
from courier.tsp import build_distance_matrix, nearest_neighbor, two_opt, tour_length, brute_force_tsp
from courier.planner import load_dataset, plan_deliveries

ROOT = os.path.join(os.path.dirname(__file__), "..")


class TestSorting(unittest.TestCase):
    def test_all_algorithms_match_builtin(self):
        r = random.Random(1)
        data = [r.randint(0, 50) for _ in range(300)]          # many duplicates
        expected = sorted(data)
        for name, fn in ALGORITHMS.items():
            self.assertEqual(fn(data), expected, name)

    def test_stability(self):
        data = [(1, "a"), (0, "b"), (1, "c"), (0, "d")]
        self.assertEqual(ALGORITHMS["Merge Sort"](data, key=lambda x: x[0]),
                         [(0, "b"), (0, "d"), (1, "a"), (1, "c")])

    def test_empty_and_single(self):
        for fn in ALGORITHMS.values():
            self.assertEqual(fn([]), [])
            self.assertEqual(fn([5]), [5])

    def test_parcel_order(self):
        _, parcels, _ = load_dataset(os.path.join(ROOT, "data/small_dataset.json"))
        keys = [p.sort_key for p in sort_parcels(parcels)]
        self.assertEqual(keys, sorted(keys))


class TestKnapsack(unittest.TestCase):
    def test_matches_bruteforce(self):
        r = random.Random(2)
        for _ in range(40):
            n = r.randint(1, 10)
            w = [r.randint(1, 15) for _ in range(n)]
            v = [r.randint(1, 100) for _ in range(n)]
            cap = r.randint(5, 40)
            res = knapsack_dp(w, v, cap)
            self.assertEqual(res.total_value, knapsack_bruteforce(w, v, cap)[0])
            self.assertLessEqual(res.total_weight, cap)
            self.assertEqual(sum(v[i] for i in res.selected), res.total_value)

    def test_textbook_example(self):
        res = knapsack_dp([1, 3, 4, 5], [1, 4, 5, 7], 7)
        self.assertEqual(res.total_value, 9)


class TestGraph(unittest.TestCase):
    def test_indirect_path_is_shorter(self):
        g = Graph(4)
        g.add_edge(0, 1, 10); g.add_edge(0, 2, 3); g.add_edge(2, 1, 4); g.add_edge(1, 3, 2)
        dist, prev = dijkstra(g, 0)
        self.assertEqual(dist, [0, 7, 3, 9])
        self.assertEqual(reconstruct_path(prev, 0, 3), [0, 2, 1, 3])

    def test_heap_equals_array_version(self):
        g = random_city_graph(80, seed=9)
        self.assertEqual(dijkstra(g, 0)[0], dijkstra_array(g, 0)[0])

    def test_unreachable(self):
        g = Graph(3); g.add_edge(0, 1, 1)
        self.assertEqual(dijkstra(g, 0)[0][2], float("inf"))


class TestTSP(unittest.TestCase):
    def test_nn_visits_all_once_and_is_close_to_optimal(self):
        for s in range(10):
            g = random_city_graph(30, seed=s)
            nodes = random.Random(s).sample(range(30), 7)
            mat, _ = build_distance_matrix(g, nodes)
            t = nearest_neighbor(mat)
            self.assertEqual(sorted(t), list(range(7)))
            opt = brute_force_tsp(mat)[1]
            self.assertGreaterEqual(tour_length(t, mat), opt - 1e-9)
            self.assertLessEqual(tour_length(two_opt(t, mat), mat), tour_length(t, mat) + 1e-9)


class TestPipeline(unittest.TestCase):
    def test_every_parcel_delivered_exactly_once(self):
        for name in ["small", "large"]:
            g, parcels, cfg = load_dataset(os.path.join(ROOT, f"data/{name}_dataset.json"))
            trips, heavy, _ = plan_deliveries(g, parcels, cfg["capacity"])
            ids = [p.pid for t in trips for p in t.parcels]
            self.assertEqual(sorted(ids), sorted(p.pid for p in parcels))
            for t in trips:
                self.assertLessEqual(t.total_weight, cfg["capacity"])
                self.assertEqual(t.full_path[0], 0); self.assertEqual(t.full_path[-1], 0)


if __name__ == "__main__":
    unittest.main()
