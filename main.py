"""Exact 0/1 knapsack solver for the make.fun bounty
"0/1 Knapsack Blitz: Fastest Solver Wins".

Reads one batch of cases from /input/<id>.in (the only file in /input)
and writes one answer line per case to /output/<id>.out.
Falls back to stdin/stdout when /input is absent, for local testing.

Method per case (every case meets at least one of these bounds):
  all usable items fit  -> their total value
  n <= 30               -> meet in the middle
  n * W <= 2,000,000    -> DP over capacities
  n * total value <= 2,000,000 -> DP over values
  otherwise             -> exact Pareto-frontier fallback
"""

import os
import sys
from bisect import bisect_right

NEG = -10**18
INF = 10**18


def solve_capacity(items, W):
    dp = [NEG] * (W + 1)
    dp[0] = 0
    for wi, vi in items:
        shifted = [x + vi for x in dp[:W + 1 - wi]]
        dp[wi:] = map(max, dp[wi:], shifted)
    return max(dp)


def solve_value(items, W, total_value):
    dp = [INF] * (total_value + 1)
    dp[0] = 0
    for wi, vi in items:
        shifted = [x + wi for x in dp[:total_value + 1 - vi]]
        dp[vi:] = map(min, dp[vi:], shifted)
    for v in range(total_value, -1, -1):
        if dp[v] <= W:
            return v
    return 0


def _pareto(pairs):
    pairs.sort()
    out = []
    best = -1
    for w, v in pairs:
        if v > best:
            out.append((w, v))
            best = v
    return out


def solve_mitm(items, W):
    n = len(items)
    half = n // 2

    def subsets(part):
        res = [(0, 0)]
        for wi, vi in part:
            res += [(w + wi, v + vi) for (w, v) in res]
        return res

    A = _pareto(subsets(items[:half]))
    B = _pareto(subsets(items[half:]))
    b_weights = [w for w, _ in B]
    b_values = [v for _, v in B]
    best = 0
    for w_a, v_a in A:
        if w_a > W:
            continue
        i = bisect_right(b_weights, W - w_a) - 1
        if i >= 0:
            tot = v_a + b_values[i]
            if tot > best:
                best = tot
    return best


def solve_sparse(items, W):
    frontier = [(0, 0)]
    for wi, vi in items:
        cand = [(w + wi, v + vi) for (w, v) in frontier if w + wi <= W]
        frontier = _pareto(frontier + cand)
    return max(v for _, v in frontier)


def solve_case(n, W, raw_items):
    # A zero-value item can never raise the total, so it is never taken.
    items = [(w, v) for (w, v) in raw_items if w <= W and v > 0]
    if not items:
        return 0
    total_weight = sum(w for w, _ in items)
    if total_weight <= W:
        return sum(v for _, v in items)
    m = len(items)
    total_value = sum(v for _, v in items)
    if m <= 30:
        return solve_mitm(items, W)
    cost_cap = m * W
    cost_val = m * total_value
    if cost_cap <= 2_000_000 and cost_cap <= cost_val:
        return solve_capacity(items, W)
    if cost_val <= 2_000_000:
        return solve_value(items, W, total_value)
    if cost_cap <= 2_000_000:
        return solve_capacity(items, W)
    return solve_sparse(items, W)


def solve_all(data):
    nums = list(map(int, data.split()))
    if not nums:
        return []
    t = nums[0]
    idx = 1
    out = []
    for _ in range(t):
        if idx + 1 >= len(nums):
            break
        n = nums[idx]
        W = nums[idx + 1]
        idx += 2
        raw = []
        for _ in range(n):
            raw.append((nums[idx], nums[idx + 1]))
            idx += 2
        out.append(solve_case(n, W, raw))
    return out


def main():
    in_dir = "/input"
    if os.path.isdir(in_dir):
        names = [f for f in os.listdir(in_dir) if f.endswith(".in")]
        if names:
            name = names[0]
            with open(os.path.join(in_dir, name), "rb") as f:
                data = f.read()
            answers = solve_all(data)
            os.makedirs("/output", exist_ok=True)
            out_name = name[:-3] + ".out"
            with open(os.path.join("/output", out_name), "w") as f:
                f.write("\n".join(map(str, answers)))
                if answers:
                    f.write("\n")
            return
    data = sys.stdin.buffer.read()
    answers = solve_all(data)
    sys.stdout.write("\n".join(map(str, answers)))
    if answers:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
