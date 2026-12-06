#!/usr/bin/env python3
"""Testcase generator for lp_sml02_matching_keys (Matching Keys).

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N <= 1,000; cases 4-6 N <= 5,000; cases 7-10 N <= 10^5.
Locksmith 1 is the grand master (the root); the other labels are shuffled, so
a master may have a larger number than an apprentice. Shapes: path (bamboo),
star, random, binary, caterpillar and broom.
Keys are either uniform in 1..R ("range"), or drawn from a pool of values up
to 10^9 built from pairs v, K - v plus K / 2 when K is even and a few values
with no partner ("pool"), or the star case "halves": 48% key 3, 48% key 7 and
4% key 5 with K = 10, so the grand master's answer is about 2.3 * 10^9 and
does not fit a 32-bit int. Most cases have an even K with K / 2 among the
keys (x = K - x pairs), and the small ranges put a key and its partner in the
same school, so matching while adding (instead of matching the whole school
first) counts too many pairs.
Case 7 is the largest path (N = 10^5, recursion 10^5 deep): walking the whole
school of every master needs about 5 * 10^9 steps and must time out.
Cases 7 to 10 are full size: bamboo, star, caterpillar and a binary tree (the
shape where small-to-large pours the most). Testcases must fit the harness's
6 MiB budget, so N stops at 10^5.
"""

import random
import sys
from pathlib import Path

MAX_N = 100_000
MAX_KEY = 10**9
MAX_K = 2 * 10**9
STRESS = ("pool", 30_000, 1_500_000_001)       # extra timing inputs (not shipped)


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


def make_keys(rng: random.Random, n: int, kind: str, size: int, k: int) -> list[int]:
    if kind == "range":
        return [rng.randint(1, size) for _ in range(n)]
    if kind == "halves":
        assert k == 10
        return [3 if t < 0.48 else 7 if t < 0.96 else 5 for t in (rng.random() for _ in range(n))]
    assert kind == "pool"
    lo, hi = max(1, k - MAX_KEY), min(MAX_KEY, k - 1)
    pool = []
    for _ in range(size // 2):
        v = rng.randint(lo, hi)
        pool += [v, k - v]
    if k % 2 == 0:
        pool += [k // 2] * 3
    pool += [rng.randint(1, MAX_KEY) for _ in range(max(1, size // 20))]
    return [rng.choice(pool) for _ in range(n)]


def make_case(rng: random.Random, n: int, shape: str, kind: str, size: int, k: int):
    parent = shape_parents(rng, n, shape)
    label = [1] + rng.sample(range(2, n + 1), n - 1)
    par = [0] * (n + 1)
    for i in range(1, n):
        par[label[i]] = label[parent[i]]
    keys = [0] + make_keys(rng, n, kind, size, k)
    return keys, par, k


def check(n: int, keys, par, k: int) -> None:
    assert 1 <= n <= MAX_N and 2 <= k <= MAX_K
    assert all(1 <= x <= MAX_KEY for x in keys[1:])
    for v in range(2, n + 1):
        assert 1 <= par[v] <= n and par[v] != v
    seen = [0] * (n + 1)
    seen[1] = 2
    for v in range(2, n + 1):                   # every locksmith reaches the grand master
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
    plans = [  # (n, shape, key kind, range or pool size, K)
        (1, "path", "range", 4, 8), (12, "random", "range", 6, 6), (1000, "random", "range", 30, 30),
        (5000, "path", "pool", 400, 1_300_000_000), (5000, "random", "range", 50, 51),
        (5000, "star", "range", 10, 10),
        (100_000, "path", "range", 1000, 1000), (100_000, "star", "halves", 0, 10),
        (100_000, "caterpillar", "range", 300, 301), (100_000, "binary", "range", 2000, 2000),
    ]
    for index, (n, shape, kind, size, k) in enumerate(plans, start=1):
        rng = random.Random(20261208 + index)
        keys, par, k = make_case(rng, n, shape, kind, size, k)
        check(n, keys, par, k)
        lines = [f"{n} {k}", " ".join(map(str, keys[1:])), " ".join(map(str, par[2:]))]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
