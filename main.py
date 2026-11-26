"""Smart Courier Planner - command line demo.

Usage:
    python main.py                                  # small dataset
    python main.py --dataset data/large_dataset.json --two-opt
    python main.py --save                           # also writes PNG charts + JSON into outputs/
"""
import argparse, json, os, sys
from courier.planner import load_dataset, plan_deliveries, late_parcels
from courier.models import PRIORITY_NAMES
from courier.sorting import sort_parcels
from courier.visualize import plot_routes, plot_dp_heatmap

LINE = "=" * 78


def main():
    ap = argparse.ArgumentParser(description="Smart Courier Planner")
    ap.add_argument("--dataset", default="data/small_dataset.json")
    ap.add_argument("--capacity", type=int, help="override vehicle capacity (kg)")
    ap.add_argument("--two-opt", action="store_true", help="improve NN route with 2-opt")
    ap.add_argument("--save", action="store_true", help="save charts/JSON in outputs/")
    ap.add_argument("--tag", default=None, help="file-name prefix for saved outputs")
    a = ap.parse_args()

    g, parcels, cfg = load_dataset(a.dataset)
    cap = a.capacity or cfg["capacity"]
    tag = a.tag or os.path.splitext(os.path.basename(a.dataset))[0]

    print(LINE); print(f" SMART COURIER PLANNER  |  {cfg['name']}"); print(LINE)
    print(f" Locations: {g.n}   Roads: {g.edge_count}   Parcels: {len(parcels)}   Vehicle capacity: {cap} kg\n")

    # ---- Phase 2a: sorting evidence
    ordered = sort_parcels(parcels)
    print("STEP 1: PARCELS AFTER MERGE SORT (priority -> deadline -> fee)")
    print(f" {'#':>2} {'ID':<5} {'Priority':<9} {'Deadline':>8} {'Weight':>6} {'Fee':>5} {'Value':>6}  Destination")
    for i, p in enumerate(ordered, 1):
        print(f" {i:>2} {p.pid:<5} {PRIORITY_NAMES[p.priority]:<9} {p.deadline:>6} h {p.weight:>4}kg {p.fee:>5} {p.value:>6}  {g.names[p.dest]}")

    trips, heavy, timer = plan_deliveries(g, parcels, cap, cfg["depot"], cfg["speed_kmph"],
                                          cfg["load_time_hr"], cfg["service_time_hr"], use_two_opt=a.two_opt)
    if heavy:
        print("\n! Parcels heavier than the vehicle capacity (cannot be delivered):", [p.pid for p in heavy])

    total_km = 0
    for t in trips:
        total_km += t.distance
        print("\n" + "-" * 78)
        print(f"TRIP {t.number}   (dispatch at t = {t.start_time:.2f} h)")
        print("-" * 78)
        print(f"STEP 2: KNAPSACK DP -> {len(t.parcels)} parcels, load {t.total_weight}/{cap} kg, total value {t.total_value}")
        print("   Selected:", ", ".join(p.pid for p in t.parcels))
        print("STEP 3: DIJKSTRA shortest paths between depot and stops (all stops reachable)")
        print("STEP 4: NEAREST-NEIGHBOUR TSP ROUTE" + (" + 2-opt" if a.two_opt else ""))
        print("   Stop order :", " -> ".join(g.names[s] for s in t.stops) + " -> " + g.names[t.stops[0]])
        if g.n <= 15:
            print("   Full path  :", " -> ".join(g.names[s] for s in t.full_path))
        else:
            print("   Full path  :", " -> ".join(str(s) for s in t.full_path))
        print(f"   Route length: {t.distance:.1f} km   |   returns at t = {t.end_time:.2f} h")
        late = late_parcels(t)
        print("   Deadline check:", "all parcels on time" if not late else
              f"{len(late)} LATE -> " + ", ".join(f"{p.pid} (ETA {t.etas[p.dest]:.1f}h > {p.deadline}h)" for p in late[:3]) + (" ..." if len(late) > 3 else ""))
        if a.save:
            plot_dp_heatmap(t.dp_table, f"outputs/{tag}_dp_trip{t.number}.png",
                            f"Knapsack DP table - trip {t.number}") if t.number == 1 else None

    print("\n" + LINE)
    print(f" SUMMARY: {len(trips)} trip(s), total distance {total_km:.1f} km, "
          f"parcels delivered {sum(len(t.parcels) for t in trips)}/{len(parcels)}")
    print(" RUNTIME OF MAJOR STEPS:")
    for k, v in timer.items():
        print(f"   {k:<28} {v*1000:9.3f} ms")
    print(LINE)

    if a.save:
        os.makedirs("outputs", exist_ok=True)
        plot_routes(g, trips, f"outputs/{tag}_routes.png", f"Delivery routes - {cfg['name']}")
        json.dump({"dataset": cfg["name"], "total_km": round(total_km, 2),
                   "trips": [{"trip": t.number, "parcels": [p.pid for p in t.parcels], "weight": t.total_weight,
                              "value": t.total_value, "stops": t.stops, "path": t.full_path,
                              "km": round(t.distance, 2)} for t in trips],
                   "runtime_ms": {k: round(v * 1000, 3) for k, v in timer.items()}},
                  open(f"outputs/{tag}_result.json", "w"), indent=1)
        print(f" Saved outputs/{tag}_routes.png, outputs/{tag}_result.json")


if __name__ == "__main__":
    main()
