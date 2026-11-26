"""Data models: Parcel and Trip."""
from dataclasses import dataclass, field
from typing import List

# Priority levels: 1 = Express, 2 = Standard, 3 = Economy
PRIORITY_NAMES = {1: "Express", 2: "Standard", 3: "Economy"}
# Multiplier used to convert a parcel's fee into its "knapsack value"
PRIORITY_MULTIPLIER = {1: 3, 2: 2, 3: 1}


@dataclass
class Parcel:
    pid: str          # parcel id, e.g. "P01"
    dest: int         # destination node id in the city graph
    weight: int       # weight in kg (integer, needed for DP table)
    priority: int     # 1 (Express) .. 3 (Economy)
    deadline: int     # delivery deadline, hours after the day starts
    fee: int          # delivery fee in rupees

    @property
    def value(self) -> int:
        """Value used by the 0/1 knapsack = fee x priority multiplier."""
        return self.fee * PRIORITY_MULTIPLIER[self.priority]

    @property
    def sort_key(self):
        """Sorting key: priority first, then earliest deadline, then higher fee."""
        return (self.priority, self.deadline, -self.fee)


@dataclass
class Trip:
    number: int
    parcels: List[Parcel] = field(default_factory=list)
    total_weight: int = 0
    total_value: int = 0
    stops: List[int] = field(default_factory=list)       # TSP order (starts with depot)
    full_path: List[int] = field(default_factory=list)   # expanded node-by-node path
    distance: float = 0.0
    start_time: float = 0.0
    etas: dict = field(default_factory=dict)             # node -> arrival time (hours)
    dp_table: list = None
