"""Phase 2 (part 2): 0/1 Knapsack by Dynamic Programming - choose parcels for one trip."""
from dataclasses import dataclass
from itertools import combinations
from typing import List


@dataclass
class KnapsackResult:
    selected: List[int]      # indices of chosen items
    total_value: int
    total_weight: int
    table: list              # full DP table (n+1) x (W+1)


def knapsack_dp(weights, values, capacity) -> KnapsackResult:
    """Classic bottom-up DP.  Time O(n*W), space O(n*W).

    dp[i][w] = best value using the first i items with capacity w
    dp[i][w] = max( dp[i-1][w],  dp[i-1][w - wt_i] + val_i )   (if wt_i <= w)
    """
    n = len(weights)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        wt, val = weights[i - 1], values[i - 1]
        prev, cur = dp[i - 1], dp[i]
        cur[:] = prev
        for w in range(wt, capacity + 1):
            cand = prev[w - wt] + val
            if cand > cur[w]:
                cur[w] = cand
    # back-tracking to find which items were taken
    chosen, w = [], capacity
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            chosen.append(i - 1)
            w -= weights[i - 1]
    chosen.reverse()
    return KnapsackResult(chosen, dp[n][capacity], sum(weights[i] for i in chosen), dp)


def knapsack_greedy(weights, values, capacity):
    """Greedy by value/weight ratio - fast but NOT always optimal (comparison only)."""
    order = sorted(range(len(weights)), key=lambda i: values[i] / weights[i], reverse=True)
    chosen, used, total = [], 0, 0
    for i in order:
        if used + weights[i] <= capacity:
            chosen.append(i); used += weights[i]; total += values[i]
    return sorted(chosen), total


def knapsack_bruteforce(weights, values, capacity):
    """Exhaustive O(2^n) check used only in unit tests for small n."""
    best, best_set = 0, ()
    n = len(weights)
    for r in range(n + 1):
        for comb in combinations(range(n), r):
            if sum(weights[i] for i in comb) <= capacity:
                v = sum(values[i] for i in comb)
                if v > best:
                    best, best_set = v, comb
    return best, list(best_set)
