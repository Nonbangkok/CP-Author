#!/usr/bin/env python3
"""Testcase generator for lp_tdp01_market_day.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N <= 500 (N = 1 included); cases 4-6 N <= 2,000; cases 7-10
N <= 5 * 10^4. Every case mixes towns without stalls (c = 0) with busy ones and
uses road lengths that differ, so the stall counts and the weights both matter.
Shapes: path with town 1 at one end (case 7, the TLE case for the walk from
every town, 5 * 10^4 deep so a recursive DFS overflows the stack), star with a
random centre (case 8), random, caterpillar, deep random, a broom (long handle,
many bristles), and stalls concentrated in a few far-away towns.
The path case (c and w up to 10^4) has answers up to about 5.7 * 10^16 (64-bit).
Only cases 7 and 8 are full size: the 6 MiB testcase budget.
"""

import random
import sys
from pathlib import Path

MAX_N = 50_000
MAX_C = 10**4
MAX_W = 10**4

Edge = tuple[int, int, int]


def shape_parents(rng: random.Random, n: int, shape: str) -> list[int]:
    parent = [-1] * n
    spine = max(1, n // 10)
    for i in range(1, n):
        if shape == "random":
            parent[i] = rng.randrange(i)
        elif shape == "path":
            parent[i] = i - 1
        elif shape == "star":
            parent[i] = 0
        elif shape == "caterpillar":
            parent[i] = i - 1 if i < spine else rng.randrange(spine)
        elif shape == "deep":
            parent[i] = rng.randrange(max(0, i - 3), i)
        elif shape == "broom":  # a handle of n/2 nodes, the rest hang off its end
            parent[i] = i - 1 if i <= n // 2 else n // 2
        else:
            raise ValueError(shape)
    return parent


def make_case(rng: random.Random, n: int, shape: str, w_low: int, zero_share: float,
              one_first: bool, hot: int = 0) -> tuple[list[int], list[Edge]]:
    """Stall counts c[1..n] and shuffled edges. one_first keeps town 1 at
    position 0 of the shape (the end of a path); hot > 0 puts every stall in
    `hot` random towns."""
    parent = shape_parents(rng, n, shape)
    if one_first:
        label = [1] + rng.sample(range(2, n + 1), n - 1)
    else:
        label = rng.sample(range(1, n + 1), n)
    edges: list[Edge] = []
    for i in range(1, n):
        u, v = label[i], label[parent[i]]
        w = rng.randint(w_low, MAX_W)
        edges.append((u, v, w) if rng.random() < 0.5 else (v, u, w))
    rng.shuffle(edges)
    if hot:
        c = [0] * n
        for town in rng.sample(range(n), hot):
            c[town] = rng.randint(MAX_C // 2, MAX_C)
    else:
        c = [0 if rng.random() < zero_share else rng.randint(1, MAX_C) for _ in range(n)]
    return c, edges


def check(n: int, c: list[int], edges: list[Edge], cap: int) -> None:
    assert 1 <= n <= cap <= MAX_N and len(c) == n and len(edges) == n - 1
    assert all(0 <= x <= MAX_C for x in c)
    root = list(range(n + 1))

    def find(x: int) -> int:
        while root[x] != x:
            root[x] = root[root[x]]
            x = root[x]
        return x

    for u, v, w in edges:
        assert 1 <= u <= n and 1 <= v <= n and u != v and 1 <= w <= MAX_W
        a, b = find(u), find(v)
        assert a != b, "cycle"
        root[a] = b


def main() -> None:
    out = Path(sys.argv[1])
    plans = [  # (n, shape, lowest w, share of c = 0, town 1 at the start, hot towns, cap)
        (1, "path", 1, 0.0, True, 0, 500),
        (500, "random", 1, 0.3, False, 0, 500),
        (500, "path", 1, 0.2, False, 0, 500),
        (2000, "random", 1, 0.2, False, 0, 2000),
        (2000, "star", 1, 0.1, False, 0, 2000),
        (2000, "caterpillar", 1, 0.0, False, 7, 2000),
        (MAX_N, "path", 9000, 0.05, True, 0, MAX_N),   # slow.cpp must TLE here
        (MAX_N, "star", 9000, 0.05, False, 0, MAX_N),
        (15_000, "broom", 1, 0.5, True, 0, MAX_N),
        (15_000, "deep", 1, 0.0, False, 30, MAX_N),
    ]
    for index, (n, shape, w_low, zeros, one_first, hot, cap) in enumerate(plans, start=1):
        rng = random.Random(20261208 + 100 + index)
        c, edges = make_case(rng, n, shape, w_low, zeros, one_first, hot)
        check(n, c, edges, cap)
        lines = [str(n), " ".join(map(str, c))] + [f"{u} {v} {w}" for u, v, w in edges]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
