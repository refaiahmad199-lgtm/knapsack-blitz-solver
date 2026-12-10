import os
from bisect import bisect_right


def compress_by_weight(items, capacity):
    """Keep only the best values per weight.

    A feasible solution can use at most capacity // w items of weight w,
    so lower-valued items of that weight can never be needed.
    """
    groups = {}
    for w, v in items:
        if w in groups:
            groups[w].append(v)
        else:
            groups[w] = [v]
    kept = []
    for w, values in groups.items():
        limit = capacity // w
        if len(values) > limit:
            values.sort(reverse=True)
            del values[limit:]
        kept.extend((w, v) for v in values)
    return kept


def compress_by_value(items, total_value):
    """Keep only the lightest items per value (mirror of the above)."""
    groups = {}
    for w, v in items:
        if v in groups:
            groups[v].append(w)
        else:
            groups[v] = [w]
    kept = []
    for v, weights in groups.items():
        limit = total_value // v
        if len(weights) > limit:
            weights.sort()
            del weights[limit:]
        kept.extend((w, v) for w in weights)
    return kept


def dp_by_capacity(items, capacity):
    if len(items) > 300:
        items = compress_by_weight(items, capacity)
    items = sorted(items)
    dp = [0] * (capacity + 1)
    reach = 0
    for w, v in items:
        new_reach = reach + w
        if new_reach > capacity:
            new_reach = capacity
        if new_reach > reach:
            # Capacities newly reachable inherit the best value so far.
            dp[reach + 1:new_reach + 1] = [dp[reach]] * (new_reach - reach)
            reach = new_reach
        # Snapshot semantics: the comprehension finishes before the slice
        # assignment, so each item is used at most once. Only capacities
        # up to the total weight seen so far can change.
        dp[w:reach + 1] = [
            a if a >= b + v else b + v for a, b in zip(dp[w:reach + 1], dp)
        ]
    return dp[reach]


def dp_by_value(items, capacity, total_value):
    if len(items) > 300:
        items = compress_by_value(items, total_value)
    inf = 4_000_000_000_000_000_000
    dp = [inf] * (total_value + 1)
    dp[0] = 0
    reach = 0
    for w, v in items:
        reach += v
        # Values above the total seen so far are unreachable; skip them.
        dp[v:reach + 1] = [
            a if a <= b + w else b + w for a, b in zip(dp[v:reach + 1], dp)
        ]
    for value in range(reach, -1, -1):
        if dp[value] <= capacity:
            return value
    return 0


def pareto(subsets):
    """Drop dominated (weight, value) pairs; weights and values increase."""
    subsets.sort(key=lambda p: (p[0], -p[1]))
    weights = []
    values = []
    best = -1
    for w, v in subsets:
        if v > best:
            weights.append(w)
            values.append(v)
            best = v
    return weights, values


def enumerate_subsets(items, capacity):
    subsets = [(0, 0)]
    for w, v in items:
        subsets += [
            (sw + w, sv + v) for sw, sv in subsets if sw + w <= capacity
        ]
    return subsets


def meet_in_the_middle(items, capacity):
    half = len(items) // 2
    left_w, left_v = pareto(enumerate_subsets(items[:half], capacity))
    right = enumerate_subsets(items[half:], capacity)
    best = 0
    for w, v in right:
        i = bisect_right(left_w, capacity - w) - 1
        if i >= 0:
            total = v + left_v[i]
            if total > best:
                best = total
    return best


def solve_case(items, capacity):
    # Drop items that can never be taken or never help.
    items = [(w, v) for w, v in items if w <= capacity and v > 0]
    if not items:
        return 0
    total_weight = 0
    total_value = 0
    for w, v in items:
        total_weight += w
        total_value += v
    if total_weight <= capacity:
        return total_value

    n = len(items)
    # Estimate work for each feasible method and pick the cheapest.
    # DP cells are cheap list-comprehension steps; MITM subsets cost more
    # per unit (tuple building, sorting, binary search), hence the factor.
    best_method = None
    best_cost = None
    if capacity <= 2_000_000:
        best_method = "capacity"
        best_cost = n * (capacity + 1)
    if total_value <= 2_000_000:
        cost = n * (total_value + 1)
        if best_cost is None or cost < best_cost:
            best_method = "value"
            best_cost = cost
    if n <= 32:
        cost = (1 << ((n + 1) // 2)) * 8
        if best_cost is None or cost < best_cost:
            best_method = "mitm"
            best_cost = cost

    if best_method == "capacity":
        return dp_by_capacity(items, capacity)
    if best_method == "value":
        return dp_by_value(items, capacity, total_value)
    if best_method == "mitm":
        return meet_in_the_middle(items, capacity)
    # Outside the guaranteed bounds: fall back to the smaller DP axis.
    if capacity <= total_value:
        return dp_by_capacity(items, capacity)
    return dp_by_value(items, capacity, total_value)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = sorted(os.listdir(in_dir))
    in_name = next((name for name in names if name.endswith(".in")), names[0])
    with open(os.path.join(in_dir, in_name), "rb") as f:
        data = f.read()
    numbers = list(map(int, data.split()))
    if not numbers:
        answers = []
    else:
        t = numbers[0]
        pos = 1
        answers = []
        for _ in range(t):
            n = numbers[pos]
            capacity = numbers[pos + 1]
            pos += 2
            segment = numbers[pos:pos + 2 * n]
            pos += 2 * n
            items = list(zip(segment[0::2], segment[1::2]))
            answers.append(str(solve_case(items, capacity)))
    os.makedirs(out_dir, exist_ok=True)
    out_name = os.path.splitext(in_name)[0] + ".out"
    out_path = os.path.join(out_dir, out_name)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(answers))
        if answers:
            f.write("\n")
    os.chmod(out_path, 0o644)


if __name__ == "__main__":
    main()
