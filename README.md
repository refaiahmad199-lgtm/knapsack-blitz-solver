# Knapsack Blitz Solver

[![make.fun](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/refaiahmad199-lgtm/knapsack-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/refaiahmad199-lgtm/knapsack-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

A fast 0/1 knapsack solver in pure Python 3.13 stdlib. It reads the single
`/input/<id>.in` file and writes one maximum-value answer per case to
`/output/<id>.out`.

## Run

```sh
python3 main.py
```

## Entry

Per case, unusable items (overweight or zero value) are dropped and the
all-fit case is answered by summation. Otherwise the solver estimates the
work of each feasible method and picks the cheapest: DP by capacity, DP by
value (minimum weight per value), or meet-in-the-middle with Pareto pruning
for small n. Both DPs use snapshot slice comprehensions so each item is used
at most once, touching only the reachable prefix of the table, and when many
items share a weight (or value) they are first
compressed to the best few per group — a feasible solution can use at most
`capacity // w` items of weight `w`, so the rest can never be needed. Input
is parsed in one pass with `map(int, data.split())`.
