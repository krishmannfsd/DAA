"""Integration layer: sorting -> knapsack -> Dijkstra -> TSP, repeated trip by trip."""
import json
import time
from .models import Parcel, Trip
from .graph import Graph
from .sorting import sort_parcels
from .knapsack import knapsack_dp
from .tsp import build_distance_matrix, nearest_neighbor, two_opt, tour_length, expand_route


def load_dataset(path):
    """Read a JSON dataset -> (graph, parcels, config)."""
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    nodes = d["nodes"]
    g = Graph(len(nodes), names=[n["name"] for n in nodes],
              coords=[(n["x"], n["y"]) for n in nodes])
    for u, v, w in d["edges"]:
        g.add_edge(u, v, w)
    parcels = [Parcel(**p) for p in d["parcels"]]
    cfg = {"name": d.get("name", path), "capacity": d["capacity"], "depot": d.get("depot", 0),
           "speed_kmph": d.get("speed_kmph", 30), "load_time_hr": d.get("load_time_hr", 0.5),
           "service_time_hr": d.get("service_time_hr", 0.1)}
    return g, parcels, cfg


def plan_deliveries(graph, parcels, capacity, depot=0, speed=30.0, load_time=0.5,
                    service_time=0.1, use_two_opt=False, timer=None):
    """Full pipeline.  `timer` (dict) collects the runtime of each major step."""
    timer = timer if timer is not None else {}

    def tick(name, t0):
        timer[name] = timer.get(name, 0.0) + (time.perf_counter() - t0)

    # Step 1 - sort all parcels by priority / deadline (Merge Sort)
    t0 = time.perf_counter()
    queue = sort_parcels(parcels)
    tick("1. Sorting (Merge Sort)", t0)

    too_heavy = [p for p in queue if p.weight > capacity]
    queue = [p for p in queue if p.weight <= capacity]

    trips, clock, n = [], 0.0, 1
    while queue:
        trip = Trip(number=n, start_time=clock)

        # Step 2 - DP picks the best subset for this trip
        t0 = time.perf_counter()
        res = knapsack_dp([p.weight for p in queue], [p.value for p in queue], capacity)
        tick("2. Knapsack DP", t0)
        chosen = set(res.selected)
        trip.parcels = [queue[i] for i in res.selected]
        trip.total_weight, trip.total_value, trip.dp_table = res.total_weight, res.total_value, res.table
        queue = [p for i, p in enumerate(queue) if i not in chosen]   # keeps sorted order

        # Step 3 - Dijkstra between depot + all destinations -> distance matrix
        t0 = time.perf_counter()
        dests = sorted({p.dest for p in trip.parcels} - {depot})
        nodes = [depot] + dests
        mat, prevs = build_distance_matrix(graph, nodes)
        tick("3. Dijkstra (all stops)", t0)

        # Step 4 - Nearest-Neighbour TSP approximation (optional 2-opt)
        t0 = time.perf_counter()
        order = nearest_neighbor(mat, 0)
        trip.nn_distance = tour_length(order, mat)
        if use_two_opt:
            order = two_opt(order, mat)
        tick("4. TSP Nearest Neighbour", t0)

        trip.stops = [nodes[i] for i in order]
        trip.distance = tour_length(order, mat)
        trip.full_path = expand_route(trip.stops, prevs)

        # ETA of every stop (travel time + service time at earlier stops)
        t, served = clock, 0
        for a, b in zip(order, order[1:]):
            t += mat[a][b] / speed + (service_time if served else 0)
            trip.etas[nodes[b]] = t
            served += 1
        trip.end_time = t + mat[order[-1]][0] / speed
        clock = trip.end_time + load_time
        trips.append(trip)
        n += 1
    return trips, too_heavy, timer


def late_parcels(trip):
    return [p for p in trip.parcels if p.dest in trip.etas and trip.etas[p.dest] > p.deadline]
