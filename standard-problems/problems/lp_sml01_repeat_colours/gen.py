#!/usr/bin/env python3
"""Testcase generator for lp_sml01_repeat_colours (Repeat Colours).

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N <= 1,000; cases 4-6 N <= 5,000; cases 7-10 N <= 10^5.
Employee 1 is the boss of the company (the root); the other labels are
shuffled, so a boss may have a larger number than the people under them.
Shapes: path (bamboo), star, random, binary, caterpillar and broom. Colours
come from a pool of the given size, either 1..pool or distinct values up to
10^9 (so a plain array indexed by colour does not work); small pools give many
repeated colours, large pools few.
Case 7 is the largest path (N = 10^5, recursion 10^5 deep): walking the whole
team of every employee needs about 5 * 10^9 steps and must time out.
Cases 7 to 10 are full size: bamboo, star, caterpillar and a binary tree (the
shape where small-to-large pours the most). Testcases must fit the harness's
6 MiB budget, so N stops at 10^5.
"""

import random
import sys
from pathlib import Path

MAX_N = 100_000
MAX_C = 10**9


def shape_parents(rng: random.Random, n: int, shape: str) -> list[int]:
    """parent[i] for vertices 0..n-1 before relabelling; vertex 0 is the root."""
    parent = [-1] * n
    for i in range(1, n):
        if shape == "random":
            parent[i] = rng.randrange(max(0, i - 50), i) if rng.random() < 0.5 else rng.randrange(i)
        elif shape == "path":
            parent[i] = i - 1
        elif shape == "star":
            parent[i] = 0
        elif shape == "binary":
            parent[i] = (i - 1) // 2
        elif shape == "caterpillar":
            spine = max(1, n // 3)
            parent[i] = i - 1 if i < spine else rng.randrange(spine)
        elif shape == "broom":
            handle = max(1, n // 2)
            parent[i] = i - 1 if i < handle else handle - 1
        else:
            raise ValueError(shape)
    return parent


def make_case(rng: random.Random, n: int, shape: str, pool: int, big: bool):
    parent = shape_parents(rng, n, shape)
    label = [1] + rng.sample(range(2, n + 1), n - 1)
    par = [0] * (n + 1)
    for i in range(1, n):
        par[label[i]] = label[parent[i]]
    values = rng.sample(range(1, MAX_C + 1), pool) if big else list(range(1, pool + 1))
    col = [0] + [rng.choice(values) for _ in range(n)]
    return col, par


def check(n: int, col, par) -> None:
    assert 1 <= n <= MAX_N
    assert all(1 <= x <= MAX_C for x in col[1:])
    for v in range(2, n + 1):
        assert 1 <= par[v] <= n and par[v] != v
    seen = [0] * (n + 1)
    seen[1] = 2
    for v in range(2, n + 1):                   # every employee reaches the boss
        path = []
        x = v
        while seen[x] == 0:
            seen[x] = 1
            path.append(x)
            x = par[x]
        assert seen[x] == 2, "cycle"
        for y in path:
            seen[y] = 2


def main() -> None:
    out = Path(sys.argv[1])
    plans = [  # (n, shape, colour pool size, colours up to 10^9)
        (1, "path", 1, False), (12, "random", 3, False), (1000, "path", 40, False),
        (5000, "path", 2500, True), (5000, "random", 60, False), (5000, "star", 1500, False),
        (100_000, "path", 50_000, False), (100_000, "star", 70_000, False),
        (100_000, "caterpillar", 3000, False), (100_000, "binary", 30_000, False),
    ]
    for index, (n, shape, pool, big) in enumerate(plans, start=1):
        rng = random.Random(20261207 + index)
        col, par = make_case(rng, n, shape, pool, big)
        check(n, col, par)
        lines = [str(n), " ".join(map(str, col[1:])), " ".join(map(str, par[2:]))]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
