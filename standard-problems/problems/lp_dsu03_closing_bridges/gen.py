#!/usr/bin/env python3
"""Testcase generator for lp_dsu03_closing_bridges.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N, M <= 1,000; cases 4-6 N, M <= 3,000; cases 7-10 N, M <= 2 * 10^5.
Covers parallel bridges (closing one of a pair changes nothing), districts with
no bridge at all, a plan that closes every bridge (the last answer is N), a
dense city whose count stays 1 for a long time, and chains: path bridges
listed in path order, which a reversed-time DSU that always hangs u's root
under v's root (no union by size) joins into one long path, plus the mirror
listing for the other choice. Case 7, the largest, lists a 196,001-district
path in order and only closes bridges past its first 182,000 districts (and
bridges between its start and its far end), so that DSU builds a path about
182,000 deep and then opens a bridge at its deep end: a recursive find is that
many calls deep, and the rebuild-after-every-closure slow.cpp must time out.
Every full-size-subtask case closes parallel bridges and bridges that split
the city. Testcases must fit the harness's 6 MiB budget, so only case 7 is
full size.
"""

import random
import sys
from pathlib import Path

MAX_N = 200_000
MAX_M = 200_000

Edge = tuple[int, int]


def random_graph(rng: random.Random, n: int, m: int, repeat: float) -> list[Edge]:
    """m random bridges; a fraction `repeat` copies an earlier bridge (parallel)."""
    edges: list[Edge] = []
    while len(edges) < m:
        if edges and rng.random() < repeat:
            u, v = rng.choice(edges)
            edges.append((v, u) if rng.random() < 0.5 else (u, v))
        else:
            u, v = rng.sample(range(1, n + 1), 2)
            edges.append((u, v))
    return edges


def clustered(rng: random.Random, n: int, m: int, k: int, repeat: float) -> list[Edge]:
    """k clusters, each a random tree plus random extra bridges inside it."""
    labels = list(range(1, n + 1))
    rng.shuffle(labels)
    clusters = [labels[i::k] for i in range(k)]
    edges: list[Edge] = []
    for c in clusters:
        for i in range(1, len(c)):
            edges.append((c[i], c[rng.randrange(i)]))
    while len(edges) < m:
        if rng.random() < repeat:
            edges.append(rng.choice(edges))
        else:
            c = rng.choice(clusters)
            if len(c) >= 2:
                edges.append(tuple(rng.sample(c, 2)))
    rng.shuffle(edges)
    return edges[:m]


def chain_case(rng: random.Random, n: int, m: int, q: int, path_len: int, keep: int,
               mirror: bool) -> tuple[list[Edge], list[int]]:
    """A path over path_len + 1 shuffled districts, listed in path order, the
    first `keep` path bridges never closed. The rest of the bridges: parallel
    copies of tail path bridges, chords inside the tail, bridges among the
    districts off the path, and bridges from the path's start to its tail.
    The plan closes q bridges, all outside the kept head."""
    order = list(range(1, n + 1))
    rng.shuffle(order)
    path = order[:path_len + 1]
    off = order[path_len + 1:]
    edges: list[Edge] = []
    for i in range(path_len):
        a, b = path[i], path[i + 1]
        edges.append((b, a) if mirror else (a, b))
    tail = path[keep:]
    extra: list[Edge] = []
    while len(edges) + len(extra) < m:
        r = rng.random()
        if r < 0.4:
            i = rng.randrange(keep, path_len)
            extra.append((path[i], path[i + 1]))                             # parallel to a tail bridge
        elif r < 0.7:
            extra.append(tuple(rng.sample(tail, 2)))
        elif r < 0.95 and len(off) >= 2:
            extra.append(tuple(rng.sample(off, 2)))
        else:
            extra.append((path[rng.randrange(10)], rng.choice(tail)))        # start <-> far end
    rng.shuffle(extra)
    edges += extra
    closable = list(range(keep + 1, len(edges) + 1))                         # 1-based, past the kept head
    plan = rng.sample(closable, q)
    return edges, plan


def validate(n: int, edges: list[Edge], plan: list[int], cap: int) -> None:
    m = len(edges)
    assert 1 <= n <= cap <= MAX_N and 1 <= m <= cap <= MAX_M
    for u, v in edges:
        assert 1 <= u <= n and 1 <= v <= n and u != v
    assert 1 <= len(plan) <= m and len(set(plan)) == len(plan)
    assert all(1 <= e <= m for e in plan)


def main() -> None:
    out = Path(sys.argv[1])
    cases: list[tuple[int, list[Edge], list[int], int]] = []

    # --- subtask 1: N, M <= 1,000
    cases.append((2, [(1, 2), (2, 1)], [2, 1], 1000))
    rng = random.Random(20261204 + 941)
    n = 1000
    edges = random_graph(rng, n, 1000, 0.1)
    plan = list(range(1, 1001))
    rng.shuffle(plan)
    cases.append((n, edges, plan, 1000))                                     # close all: ends at N
    rng = random.Random(20261204 + 942)
    edges, plan = chain_case(rng, n, 1000, 600, 700, 300, False)
    cases.append((n, edges, plan, 1000))

    # --- subtask 2: N, M <= 3,000
    rng = random.Random(20261204 + 944)
    n = 3000
    edges = random_graph(rng, n, 3000, 0.15)
    plan = list(range(1, 3001))
    rng.shuffle(plan)
    cases.append((n, edges, plan, 3000))
    rng = random.Random(20261204 + 945)
    edges = clustered(rng, n, 3000, 8, 0.05)                                 # 8 clusters, 8 bridges spare
    cases.append((n, edges, rng.sample(range(1, 3001), 2000), 3000))
    rng = random.Random(20261204 + 946)
    n = 600
    edges = clustered(rng, n, 3000, 1, 0.2)                                  # dense: stays 1 for long
    plan = list(range(1, 3001))
    rng.shuffle(plan)
    cases.append((n, edges, plan, 3000))

    # --- subtask 3: N, M <= 2 * 10^5
    rng = random.Random(20261204 + 947)
    n = MAX_N
    edges, plan = chain_case(rng, n, MAX_M, 16_000, 196_000, 182_000, False)
    cases.append((n, edges, plan, MAX_M))                                    # slow.cpp must TLE here
    rng = random.Random(20261204 + 948)
    n = 30_000
    edges = random_graph(rng, n, 40_000, 0.1)
    plan = list(range(1, 40_001))
    rng.shuffle(plan)
    cases.append((n, edges, plan, MAX_M))
    rng = random.Random(20261204 + 949)
    edges, plan = chain_case(rng, n, 30_000, 5000, 29_000, 25_000, True)
    cases.append((n, edges, plan, MAX_M))
    rng = random.Random(20261204 + 950)
    n = 10_000
    edges = clustered(rng, n, 40_000, 20, 0.6)                               # heavy parallel bridges
    cases.append((n, edges, rng.sample(range(1, 40_001), 30_000), MAX_M))

    assert len(cases) == 10
    for index, (n, edges, plan, cap) in enumerate(cases, start=1):
        validate(n, edges, plan, cap)
        lines = [f"{n} {len(edges)}"] + [f"{u} {v}" for u, v in edges]
        lines += [str(len(plan))] + [str(e) for e in plan]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
