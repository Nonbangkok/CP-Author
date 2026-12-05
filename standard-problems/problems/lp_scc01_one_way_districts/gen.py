#!/usr/bin/env python3
"""Testcase generator for lp_scc01_one_way_districts.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N, M <= 300; cases 4-6 N, M <= 3,000; cases 7-10 N, M <= 2 * 10^5.
"Clustered" graphs plant the districts: the intersections are cut into groups
in a hidden order, every group of two or more gets a cycle through all its
members plus extra roads inside it, and roads between groups only point
forward in that order, so the groups are exactly the districts. Every graph
also has repeated roads and roads from an intersection to itself, which must
not make a district look like it has a way out. Case 7 (the first of the last
subtask) is one cycle through all 200,000 intersections: the O(N (N + M))
slow.cpp must time out there and a recursive DFS would be 200,000 calls deep.
Case 8 is a one-way chain through 200,000 intersections (200,000 districts,
one dead end). Only cases 7 and 8 are full size, to stay inside the
harness's 6 MiB testcase budget.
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


def clustered(rng: random.Random, n: int, m: int, max_group: int, span: int,
              forward_share: float) -> list[Edge]:
    """Groups of 1..max_group consecutive numbers; forward roads reach at most span groups
    ahead and leave only from about 70% of the groups, so the rest are dead ends."""
    groups: list[list[int]] = []
    v = 1
    while v <= n:
        size = min(rng.randint(1, max_group), n - v + 1)
        groups.append(list(range(v, v + size)))
        v += size
    edges: list[Edge] = []
    for grp in groups:
        if len(grp) >= 2:
            ring = grp[:]
            rng.shuffle(ring)
            edges += [(ring[i], ring[(i + 1) % len(ring)]) for i in range(len(ring))]
    assert len(edges) <= m, (len(edges), m)
    senders = [k for k in range(len(groups) - 1) if rng.random() < 0.7]   # the rest never get a way out
    gid = {}
    for k, grp in enumerate(groups):
        for x in grp:
            gid[x] = k
    while len(edges) < m:
        r = rng.random()
        if r < forward_share and len(senders) >= 1:           # forward road to a later group
            k = rng.choice(senders)
            j = rng.randint(k + 1, min(len(groups) - 1, k + span))
            edges.append((rng.choice(groups[k]), rng.choice(groups[j])))
        elif r < forward_share + 0.08 and edges:              # a repeated road
            edges.append(rng.choice(edges))
        elif r < forward_share + 0.14:                        # a road back to the same intersection
            x = rng.randint(1, n)
            edges.append((x, x))
        else:                                                 # a road inside one group
            grp = groups[gid[rng.randint(1, n)]]
            edges.append((rng.choice(grp), rng.choice(grp)))
    return edges


def random_graph(rng: random.Random, n: int, m: int) -> list[Edge]:
    return [(rng.randint(1, n), rng.randint(1, n)) for _ in range(m)]


def broom(rng: random.Random, n: int, core: int, m: int) -> list[Edge]:
    """One big district 1..core with lone intersections feeding into it and hanging off it."""
    ring = list(range(1, core + 1))
    rng.shuffle(ring)
    edges = [(ring[i], ring[(i + 1) % core]) for i in range(core)]
    rest = list(range(core + 1, n + 1))
    half = len(rest) // 2
    ins, outs = rest[:half], rest[half:]
    for i, x in enumerate(ins):                               # x -> core, or x -> a later feeder
        edges.append((x, rng.randint(1, core) if i == len(ins) - 1 or rng.random() < 0.5 else rng.choice(ins[i + 1:i + 6])))
    for i, x in enumerate(outs):                              # core -> x, or an earlier hanger -> x
        edges.append((rng.randint(1, core) if i == 0 or rng.random() < 0.5 else rng.choice(outs[max(0, i - 5):i]), x))
    while len(edges) < m:
        edges.append(rng.choice(edges))
    return edges


def validate(n: int, edges: list[Edge], cap: int) -> None:
    assert 1 <= n <= cap <= MAX_N
    assert 0 <= len(edges) <= cap <= MAX_M
    for a, b in edges:
        assert 1 <= a <= n and 1 <= b <= n


def main() -> None:
    out = Path(sys.argv[1])
    cases: list[tuple[int, list[Edge], int]] = []

    # --- subtask 1: N, M <= 300
    cases.append((1, [(1, 1), (1, 1)], 300))                                   # 1 1 1
    rng = random.Random(20261205 + 811)
    cases.append((150, relabel(rng, 150, clustered(rng, 150, 300, 12, 4, 0.6)), 300))
    rng = random.Random(20261205 + 812)
    cases.append((300, relabel(rng, 300, random_graph(rng, 300, 300)), 300))

    # --- subtask 2: N, M <= 3,000
    rng = random.Random(20261205 + 814)
    cases.append((1600, relabel(rng, 1600, clustered(rng, 1600, 3000, 6, 3, 0.6)), 3000))
    rng = random.Random(20261205 + 815)
    cases.append((2000, relabel(rng, 2000, clustered(rng, 2000, 3000, 400, 2, 0.5)), 3000))
    rng = random.Random(20261205 + 816)
    cases.append((3000, relabel(rng, 3000, clustered(rng, 3000, 3000, 2, 6, 0.7)), 3000))

    # --- subtask 3: N, M <= 2 * 10^5
    rng = random.Random(20261205 + 817)
    n = MAX_N
    cases.append((n, relabel(rng, n, [(i, i % n + 1) for i in range(1, n + 1)]), MAX_N))   # 1 200000 1; slow.cpp must TLE here
    rng = random.Random(20261205 + 818)
    cases.append((n, relabel(rng, n, [(i, i + 1) for i in range(1, n)] + [(n, n)]), MAX_N))  # 200000 1 1
    rng = random.Random(20261205 + 819)
    cases.append((9000, relabel(rng, 9000, clustered(rng, 9000, 16000, 30, 5, 0.6)), MAX_N))
    rng = random.Random(20261205 + 820)
    cases.append((15000, relabel(rng, 15000, broom(rng, 15000, 7000, 15000)), MAX_N))

    assert len(cases) == 10
    for index, (n, edges, cap) in enumerate(cases, start=1):
        validate(n, edges, cap)
        lines = [f"{n} {len(edges)}"] + [f"{a} {b}" for a, b in edges]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
