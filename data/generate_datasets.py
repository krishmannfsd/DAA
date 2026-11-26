"""Generates the sample datasets (run once:  python data/generate_datasets.py)."""
import json, math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from courier.graph import random_city_graph

HERE = os.path.dirname(__file__)

# ---------------- SMALL dataset : 10 locations around Sohna / Gurugram (illustrative) -------
names = ["Sohna Hub (Depot)", "Badshahpur", "Gurugram Sec-29", "Manesar", "Pataudi",
         "Farrukhnagar", "Nuh", "Palwal", "Faridabad", "Tauru"]
xy = [(50, 30), (45, 55), (55, 75), (30, 70), (15, 55), (25, 40), (60, 8), (85, 15), (80, 60), (40, 12)]
xy = [(round(x * 0.35, 1), round(y * 0.35, 1)) for x, y in xy]   # ~35 km x 30 km area
rnd = random.Random(7)
pairs = [(0,1),(0,5),(0,9),(0,8),(0,6),(1,2),(1,3),(1,5),(2,3),(2,8),(3,4),(4,5),
         (5,9),(6,7),(6,9),(7,8),(1,8),(6,0),(4,1),(7,0)]
seen, edges = set(), []
for a, b in pairs:
    if (min(a,b), max(a,b)) in seen or a == b: continue
    seen.add((min(a,b), max(a,b)))
    edges.append([a, b, round(math.dist(xy[a], xy[b]) * rnd.uniform(1.0, 1.4), 1)])

parcels = [  # pid, dest, weight, priority, deadline(h), fee
    ("P01", 2, 12, 1, 3, 180), ("P02", 3, 8, 2, 6, 120), ("P03", 4, 15, 3, 10, 90),
    ("P04", 8, 20, 1, 4, 250), ("P05", 7, 10, 2, 8, 140), ("P06", 1, 6, 1, 2, 110),
    ("P07", 6, 18, 3, 12, 100), ("P08", 5, 9, 2, 7, 95), ("P09", 9, 14, 3, 11, 80),
    ("P10", 2, 7, 2, 6, 130), ("P11", 8, 11, 1, 5, 200), ("P12", 4, 5, 3, 12, 60),
]
small = {"name": "Small dataset (10 locations, 12 parcels)", "capacity": 50, "depot": 0,
         "speed_kmph": 30, "load_time_hr": 0.5, "service_time_hr": 0.1,
         "nodes": [{"id": i, "name": names[i], "x": xy[i][0], "y": xy[i][1]} for i in range(10)],
         "edges": edges,
         "parcels": [dict(pid=p[0], dest=p[1], weight=p[2], priority=p[3], deadline=p[4], fee=p[5]) for p in parcels]}
json.dump(small, open(os.path.join(HERE, "small_dataset.json"), "w"), indent=1)

# ---------------- LARGE dataset : 60 locations, 80 parcels -------------------------------
g = random_city_graph(60, seed=11, span=45.0)
rnd = random.Random(21)
lp = []
for i in range(80):
    pr = rnd.choices([1, 2, 3], weights=[2, 4, 4])[0]
    lp.append(dict(pid=f"P{i+1:03d}", dest=rnd.randint(1, 59), weight=rnd.randint(3, 25), priority=pr,
                   deadline={1: rnd.randint(4, 12), 2: rnd.randint(10, 24), 3: rnd.randint(20, 48)}[pr],
                   fee=rnd.randint(50, 300)))
large = {"name": "Large dataset (60 locations, 80 parcels)", "capacity": 300, "depot": 0,
         "speed_kmph": 40, "load_time_hr": 0.5, "service_time_hr": 0.1,
         "nodes": [{"id": i, "name": f"Loc-{i}" if i else "Depot", "x": g.coords[i][0], "y": g.coords[i][1]} for i in range(60)],
         "edges": [[u, v, w] for u, v, w in g.edges()], "parcels": lp}
json.dump(large, open(os.path.join(HERE, "large_dataset.json"), "w"), indent=1)

# CSV copy of small-dataset parcels (for documentation)
with open(os.path.join(HERE, "small_parcels.csv"), "w") as f:
    f.write("pid,dest,weight_kg,priority,deadline_hr,fee_rs\n")
    for p in small["parcels"]:
        f.write(f"{p['pid']},{p['dest']},{p['weight']},{p['priority']},{p['deadline']},{p['fee']}\n")
print("datasets written")
