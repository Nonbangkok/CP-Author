#!/usr/bin/env python3
"""Testcase generator for lp_tdp03_through_the_town.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N <= 500 (N = 1 and N = 2 included); cases 4-6 N <= 2,000;
cases 7-10 N <= 5 * 10^4. Shapes: random, star, caterpillar, deep random,
broom, and (case 7, the TLE case for a walk from every place) a bamboo: a path
of 49,800 places with place 1 at one end plus 200 one-road legs, so a recursive
DFS from place 1 goes about 5 * 10^4 deep and overflows the stack. Every case
after N = 2 makes the answers differ between places, so the upward branch and
the "second best when the best goes down through me" rule both matter
(skipping either one fails every case after N = 1, checked when the cases were
made). Cases 4 (a star) and 9 draw lengths from a few values so the two
longest branches often tie; the full-size star (case 8) has one longest road.
The bamboo's answers reach about 2.5 * 10^10 (64-bit).
Only cases 7 and 8 are full size: the 6 MiB testcase budget.
"""

import random
import sys
from pathlib import Path

MAX_N = 50_000
MAX_W = 10**6
LEGS = 200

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
        elif shape == "broom":  # a handle of n/2 places, the rest hang off its end
            parent[i] = i - 1 if i <= n // 2 else n // 2
        elif shape == "bamboo":  # a path of n - LEGS places, then LEGS legs on it
            parent[i] = i - 1 if i < n - LEGS else rng.randrange(n - LEGS)
        else:
            raise ValueError(shape)
    return parent


def make_case(rng: random.Random, n: int, shape: str, lengths: list[int] | None,
              one_first: bool) -> list[Edge]:
    """Shuffled edges; lengths = a few values to draw from (ties) or None for
    uniform 1..MAX_W; one_first keeps place 1 at position 0 of the shape."""
    parent = shape_parents(rng, n, shape)
    if one_first:
        label = [1] + rng.sample(range(2, n + 1), n - 1)
    else:
        label = rng.sample(range(1, n + 1), n)
    edges: list[Edge] = []
    for i in range(1, n):
        u, v = label[i], label[parent[i]]
        w = rng.choice(lengths) if lengths else rng.randint(1, MAX_W)
        edges.append((u, v, w) if rng.random() < 0.5 else (v, u, w))
    rng.shuffle(edges)
    return edges


def check(n: int, edges: list[Edge], cap: int) -> None:
    assert 1 <= n <= cap <= MAX_N and len(edges) == n - 1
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
    few = [MAX_W // 4, MAX_W // 2, MAX_W]
    plans = [  # (n, shape, lengths, place 1 at the start, cap)
        (1, "path", None, True, 500),
        (2, "path", None, True, 500),
        (500, "random", None, False, 500),
        (2000, "star", few, False, 2000),
        (2000, "caterpillar", None, False, 2000),
        (2000, "deep", None, False, 2000),
        (MAX_N, "bamboo", None, True, MAX_N),      # slow.cpp must TLE here
        (MAX_N, "star", None, False, MAX_N),
        (15_000, "random", [1, 2, 3], False, MAX_N),
        (15_000, "broom", None, False, MAX_N),
    ]
    for index, (n, shape, lengths, one_first, cap) in enumerate(plans, start=1):
        rng = random.Random(20261208 + 300 + index)
        edges = make_case(rng, n, shape, lengths, one_first)
        check(n, edges, cap)
        lines = [str(n)] + [f"{u} {v} {w}" for u, v, w in edges]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
