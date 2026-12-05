#!/usr/bin/env python3
"""Testcase generator for lp_tdp02_scout_camp.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N <= 15; cases 4-6 N <= 200; cases 7-10 N <= 2,000. Spot 1 is the
flag ground; every other label is shuffled, so p_i may be larger than i.
Values mix signs everywhere (one case is all negative), so "exactly K" bites:
the best set often has to pass through negative spots, and taking the best
spot that can be opened next is wrong on every case with 1 < K < N
(checked when the seeds were chosen). K = 1 (case 2) and K = N (case 4) pin
the two ends of the range. Shapes: random, deep, caterpillar, binary, and
"gates": negative spots that guard groups of valuable ones.
Case 7 (N = 2,000, K = 1,500) is where merging with full K-length loops
(O(N K^2), about 2 * 10^9 steps) must time out. Sums reach 10^12: 64-bit.
"""

import random
import sys
from pathlib import Path

MAX_N = 2000
MAX_A = 10**9


def shape_parents(rng: random.Random, n: int, shape: str) -> list[int]:
    parent = [-1] * n
    for i in range(1, n):
        if shape == "random":
            parent[i] = rng.randrange(i)
        elif shape == "deep":
            parent[i] = rng.randrange(max(0, i - 3), i)
        elif shape == "caterpillar":
            spine = max(1, n // 8)
            parent[i] = i - 1 if i < spine else rng.randrange(spine)
        elif shape == "binary":
            parent[i] = (i - 1) // 2
        elif shape == "gates":  # sqrt(n) gates under the root, the rest behind them
            gates = max(1, int(n**0.5))
            parent[i] = 0 if i <= gates else rng.randint(1, gates)
        else:
            raise ValueError(shape)
    return parent


def values(rng: random.Random, parent: list[int], kind: str) -> list[int]:
    n = len(parent)
    if kind == "mixed":
        return [rng.randint(-MAX_A, MAX_A) for _ in range(n)]
    if kind == "negative":
        return [rng.randint(-MAX_A, -1) for _ in range(n)]
    if kind == "gates":  # guards are expensive, what they guard is worth a lot
        out = []
        for i in range(n):
            if i == 0:
                out.append(rng.randint(-MAX_A, MAX_A))
            elif parent[i] == 0:
                out.append(rng.randint(-MAX_A, -MAX_A // 2))
            else:
                out.append(rng.randint(-MAX_A // 4, MAX_A))
        return out
    raise ValueError(kind)


def make_case(rng: random.Random, n: int, shape: str, kind: str) -> tuple[list[int], list[int]]:
    parent = shape_parents(rng, n, shape)
    label = [1] + rng.sample(range(2, n + 1), n - 1)
    a = [0] * (n + 1)
    p = [0] * (n + 1)
    vals = values(rng, parent, kind)
    for i in range(n):
        a[label[i]] = vals[i]
        if i:
            p[label[i]] = label[parent[i]]
    return a[1:], p[2:]


def check(n: int, k: int, a: list[int], p: list[int], cap: int) -> None:
    assert 1 <= k <= n <= cap <= MAX_N and len(a) == n and len(p) == n - 1
    assert all(-MAX_A <= x <= MAX_A for x in a)
    par = [0, 0] + p
    assert all(1 <= par[i] <= n and par[i] != i for i in range(2, n + 1))
    children = [[] for _ in range(n + 1)]
    for i in range(2, n + 1):
        children[par[i]].append(i)
    seen = [1]
    for u in seen:
        seen.extend(children[u])
    assert len(seen) == n, "every spot must lead back to the flag ground"


def main() -> None:
    out = Path(sys.argv[1])
    plans = [  # (n, k, shape, values, cap)
        (1, 1, "random", "negative", 15),
        (10, 1, "random", "mixed", 15),           # K = 1: only the flag ground
        (15, 9, "gates", "gates", 15),
        (200, 200, "random", "mixed", 200),       # K = N: every spot
        (200, 150, "gates", "gates", 200),
        (200, 37, "deep", "mixed", 200),
        (2000, 1500, "random", "mixed", MAX_N),   # slow.cpp must TLE here
        (2000, 1000, "gates", "gates", MAX_N),
        (2000, 777, "caterpillar", "negative", MAX_N),
        (2000, 1200, "binary", "mixed", MAX_N),
    ]
    for index, (n, k, shape, kind, cap) in enumerate(plans, start=1):
        rng = random.Random(20261208 + 200 + index)
        a, p = make_case(rng, n, shape, kind)
        check(n, k, a, p, cap)
        text = f"{n} {k}\n{' '.join(map(str, a))}\n{' '.join(map(str, p))}\n"
        (out / f"input{index:02d}.txt").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
