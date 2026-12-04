#!/usr/bin/env python3
"""Testcase generator for lp_topo01_course_order (Kitchen Order).

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N, M <= 1,000; cases 4-6 N, M <= 5,000; cases 7-10 N, M <= 2 * 10^5.
Every DAG is built from a hidden random order (each "a before b" points forward
in it) and then relabelled, so the heap really decides. Covers N = 1, M = 0
(answer 1..N), one cycle through every dish (nothing can be made: count 0 and
an empty line 2), cycles hidden among many acyclic dishes (only the dishes the
cycle cannot reach are printed), and (case 7, the largest case) one chain
through all 200,000 dishes plus one shortcut, M = 200,000: the scanning
slow.cpp needs about 4 * 10^10 steps there and must time out, and a recursive
DFS would be 200,000 calls deep. Testcases must fit the harness's 6 MiB budget,
so only case 7 is full size.
"""

import random
import sys
from pathlib import Path

MAX_N = 200_000
MAX_M = 200_000

Edge = tuple[int, int]


def relabel(rng: random.Random, n: int, edges: list[Edge]) -> list[Edge]:
    perm = list(range(1, n + 1))
    rng.shuffle(perm)
    out = [(perm[a - 1], perm[b - 1]) for a, b in edges]
    rng.shuffle(out)
    return out


def random_dag(rng: random.Random, n: int, m: int, span: int | None = None) -> list[Edge]:
    """Edges a -> b with a < b in position order (relabel afterwards). span
    limits b - a so the order is long and narrow instead of shallow."""
    seen: set[Edge] = set()
    edges: list[Edge] = []
    while len(edges) < m:
        a = rng.randint(1, n - 1)
        hi = n if span is None else min(n, a + span)
        b = rng.randint(a + 1, hi)
        if (a, b) not in seen:
            seen.add((a, b))
            edges.append((a, b))
    return edges


def chain(n: int) -> list[Edge]:
    return [(i, i + 1) for i in range(1, n)]


def with_cycle(rng: random.Random, n: int, m: int, length: int) -> list[Edge]:
    """A random DAG on positions plus one back edge that closes a cycle of
    about `length` positions along an added forward path."""
    start = rng.randint(1, n - length)
    path = [(start + i, start + i + 1) for i in range(length)]
    seen = set(path)
    edges = list(path)
    while len(edges) < m - 1:
        a = rng.randint(1, n - 1)
        b = rng.randint(a + 1, n)
        if (a, b) not in seen:
            seen.add((a, b))
            edges.append((a, b))
    edges.append((start + length, start))  # closes the cycle
    return edges


def validate(n: int, edges: list[Edge], cap: int) -> None:
    assert 1 <= n <= cap <= MAX_N
    assert 0 <= len(edges) <= cap <= MAX_M
    assert len(set(edges)) == len(edges)
    for a, b in edges:
        assert 1 <= a <= n and 1 <= b <= n and a != b


def main() -> None:
    out = Path(sys.argv[1])
    cases: list[tuple[int, list[Edge], int]] = []

    # --- subtask 1: N, M <= 1,000
    cases.append((1, [], 1000))                                              # answer 1
    rng = random.Random(20261204 + 401)
    cases.append((1000, relabel(rng, 1000, random_dag(rng, 1000, 1000)), 1000))
    rng = random.Random(20261204 + 402)
    cases.append((800, relabel(rng, 800, with_cycle(rng, 800, 1000, 3)), 1000))  # partial

    # --- subtask 2: N, M <= 5,000
    cases.append((5000, [], 5000))                                           # 1 2 ... 5000
    rng = random.Random(20261204 + 404)
    cases.append((5000, relabel(rng, 5000, random_dag(rng, 5000, 5000, span=40)), 5000))
    n = 5000                                                                 # n -> n-1 -> ... -> 1 -> n
    cases.append((n, [(b, a) for a, b in chain(n)] + [(1, n)], 5000))       # nothing: 0 and an empty line

    # --- subtask 3: N, M <= 2 * 10^5
    rng = random.Random(20261204 + 407)
    n = MAX_N
    edges = chain(n)
    edges.append((n // 2, n // 2 + 2))                                       # one shortcut, M = 2 * 10^5
    cases.append((n, relabel(rng, n, edges), MAX_N))                         # slow.cpp must TLE here
    rng = random.Random(20261204 + 408)
    cases.append((30000, relabel(rng, 30000, random_dag(rng, 30000, 45000)), MAX_N))
    rng = random.Random(20261204 + 409)
    cases.append((40000, relabel(rng, 40000, with_cycle(rng, 40000, 40000, 15000)), MAX_N))  # partial
    rng = random.Random(20261204 + 410)
    cases.append((25000, relabel(rng, 25000, random_dag(rng, 25000, 25000, span=6)), MAX_N))

    assert len(cases) == 10
    for index, (n, edges, cap) in enumerate(cases, start=1):
        validate(n, edges, cap)
        lines = [f"{n} {len(edges)}"] + [f"{a} {b}" for a, b in edges]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
