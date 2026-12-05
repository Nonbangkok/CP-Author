#!/usr/bin/env python3
"""Testcase generator for lp_brg01_weak_links.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N, M <= 300; cases 4-6 N, M <= 2,000; cases 7-10 N, M <= 2 * 10^5.

Every case except the chain and the cycle has servers joined by two or more
cables. Most of them double a cable of the DFS tree itself, so a DFS that skips
"the parent server" instead of "the cable it came in on" calls that pair a weak
link and the answer is wrong. "Blob" networks plant the answer: groups of
servers that each hold a cycle (a two-server group is a doubled cable) plus
extra cables inside, joined into a forest by links that are sometimes doubled.
"Flower" networks hang many cycles and paths off one server, which is server 1
in case 5 so the DFS root itself is the critical server. Networks may come in
several parts and may have servers with no cable at all.

Case 7 (the first of the last subtask) is one chain through 200,000 servers:
the O((N + M)^2) slow.cpp must time out there, and a recursive DFS would be
200,000 calls deep. Case 8 is one cycle through 200,000 servers. Only cases 7
and 8 are full size, to stay inside the harness's 6 MiB testcase budget.
"""

import random
import sys
from pathlib import Path

MAX_N = 200_000
MAX_M = 200_000

Edge = tuple[int, int]


def relabel(rng: random.Random, n: int, edges: list[Edge], keep_one: bool = False) -> list[Edge]:
    perm = list(range(1, n + 1))
    if keep_one:
        rest = perm[1:]
        rng.shuffle(rest)
        perm = [1] + rest
    else:
        rng.shuffle(perm)
    out = [(perm[a - 1], perm[b - 1]) if rng.random() < 0.5 else (perm[b - 1], perm[a - 1]) for a, b in edges]
    rng.shuffle(out)
    return out


def blobs(rng: random.Random, n: int, m: int, max_blob: int, link_double: float, parts: int) -> list[Edge]:
    """Groups of 1..max_blob consecutive servers, each a cycle (2 servers: a doubled cable)
    plus extra cables inside; groups joined into about `parts` trees by links, a link
    doubled with probability link_double. Extra cables fill up to m."""
    groups: list[list[int]] = []
    v = 1
    while v <= n:
        size = min(rng.randint(1, max_blob), n - v + 1)
        groups.append(list(range(v, v + size)))
        v += size
    edges: list[Edge] = []
    for grp in groups:
        if len(grp) >= 2:
            ring = grp[:]
            rng.shuffle(ring)
            edges += [(ring[i], ring[(i + 1) % len(ring)]) for i in range(len(ring))]
    for k in range(1, len(groups)):
        if rng.random() < parts / len(groups):
            continue                                         # start a new part
        j = rng.randint(max(0, k - 50), k - 1)
        a, b = rng.choice(groups[k]), rng.choice(groups[j])
        edges.append((a, b))
        if rng.random() < link_double:
            edges.append((a, b) if rng.random() < 0.5 else (b, a))
    assert len(edges) <= m, (len(edges), m)
    big = [g for g in groups if len(g) >= 2]
    while len(edges) < m and big:
        grp = rng.choice(big)
        a, b = rng.sample(grp, 2)
        edges.append((a, b))
    return edges


def tree_plus(rng: random.Random, n: int, m: int, doubles: int, chords: int, span: int) -> list[Edge]:
    """A random tree (each server hangs off one of the `span` servers before it), then
    `doubles` tree cables doubled and `chords` short cables between nearby servers."""
    par = [0, 0] + [rng.randint(max(1, v - span), v - 1) for v in range(2, n + 1)]
    edges = [(par[v], v) for v in range(2, n + 1)]
    for _ in range(doubles):
        v = rng.randint(2, n)
        edges.append((v, par[v]))
    for _ in range(chords):
        a = rng.randint(1, n)
        b = rng.randint(max(1, a - 8), min(n, a + 8))
        if a != b:
            edges.append((a, b))
    assert len(edges) <= m, (len(edges), m)
    return edges


def flower(rng: random.Random, n: int, max_petal: int) -> list[Edge]:
    """Server 1 in the middle; cycles through it (length 2 = a doubled cable), plain
    paths hanging off it and off the petals."""
    edges: list[Edge] = []
    v = 2
    petal_nodes: list[int] = []
    while v <= n:
        kind = rng.random()
        size = min(rng.randint(1, max_petal), n - v + 1)
        nodes = list(range(v, v + size))
        v += size
        if kind < 0.55:                                     # a cycle 1 - nodes - 1
            path = [1] + nodes + [1]
            edges += [(path[i], path[i + 1]) for i in range(len(path) - 1)]
            petal_nodes += nodes
        else:                                               # a path hanging off 1 or a petal
            anchor = 1 if not petal_nodes or rng.random() < 0.5 else rng.choice(petal_nodes)
            path = [anchor] + nodes
            edges += [(path[i], path[i + 1]) for i in range(len(path) - 1)]
    return edges


def random_multi(rng: random.Random, n: int, m: int) -> list[Edge]:
    edges: list[Edge] = []
    while len(edges) < m:
        if edges and rng.random() < 0.15:
            a, b = rng.choice(edges)                        # a repeated cable
        else:
            a, b = rng.sample(range(1, n + 1), 2)
        edges.append((a, b))
    return edges


def validate(n: int, edges: list[Edge], cap: int) -> None:
    assert 2 <= n <= cap <= MAX_N
    assert 1 <= len(edges) <= cap <= MAX_M
    for a, b in edges:
        assert 1 <= a <= n and 1 <= b <= n and a != b


def main() -> None:
    out = Path(sys.argv[1])
    cases: list[tuple[int, list[Edge], int]] = []

    # --- subtask 1: N, M <= 300
    cases.append((6, [(1, 2), (2, 1), (2, 3), (3, 4), (4, 2), (5, 6)], 300))
    rng = random.Random(20261205 + 911)
    cases.append((150, relabel(rng, 150, blobs(rng, 150, 300, 7, 0.4, 3)), 300))
    rng = random.Random(20261205 + 912)
    cases.append((250, relabel(rng, 250, tree_plus(rng, 250, 300, 30, 15, 250)), 300))

    # --- subtask 2: N, M <= 2,000
    rng = random.Random(20261205 + 914)
    cases.append((1330, relabel(rng, 1330, blobs(rng, 1330, 2000, 9, 0.35, 6)), 2000))
    rng = random.Random(20261205 + 915)
    cases.append((1600, relabel(rng, 1600, flower(rng, 1600, 6), keep_one=True), 2000))
    rng = random.Random(20261205 + 916)
    cases.append((1650, relabel(rng, 1650, random_multi(rng, 1650, 2000)), 2000))

    # --- subtask 3: N, M <= 2 * 10^5
    rng = random.Random(20261205 + 917)
    n = MAX_N
    cases.append((n, relabel(rng, n, [(i, i + 1) for i in range(1, n)]), MAX_N))          # slow.cpp must TLE here
    rng = random.Random(20261205 + 918)
    cases.append((n, relabel(rng, n, [(i, i % n + 1) for i in range(1, n + 1)]), MAX_N))
    rng = random.Random(20261205 + 919)
    cases.append((9000, relabel(rng, 9000, blobs(rng, 9000, 12000, 12, 0.3, 4)), MAX_N))
    rng = random.Random(20261205 + 920)
    cases.append((10000, relabel(rng, 10000, tree_plus(rng, 10000, 12000, 1000, 800, 40)), MAX_N))

    assert len(cases) == 10
    for index, (n, edges, cap) in enumerate(cases, start=1):
        validate(n, edges, cap)
        lines = [f"{n} {len(edges)}"] + [f"{a} {b}" for a, b in edges]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
