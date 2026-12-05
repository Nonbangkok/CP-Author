#!/usr/bin/env python3
"""Testcase generator for lp_brg02_bridge_tolls.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N, M, Q <= 300; cases 4-6 N, M, Q <= 3,000; cases 7-10 N, M <= 10^5,
Q <= 5 * 10^4.

Every island group is planted: groups of islands that each hold a cycle (a
two-island group is two bridges between the same pair) plus extra bridges
inside, joined into one tree by links that are sometimes doubled (a doubled
link is avoidable). "Necklace" graphs join each group to one of the last few
groups, so the tree of groups is deep. Every case except the cycle has two
bridges between the same pair of islands somewhere. Jobs mix uniform triples,
triples inside one small neighbourhood (before relabelling), and triples with
repeated islands (u = v, v = w, all three equal).

Case 7 (the first of the last subtask) is one chain through 100,000 islands
with one doubled link: the O(M^2 + Q N) slow.cpp must time out there, and a
recursive DFS would be 100,000 calls deep. Case 8 is one cycle through 100,000
islands (every answer is 0). Only cases 7 and 8 have N at the maximum, and the
largest Q is 5 * 10^4, to stay inside the harness's 6 MiB testcase budget.
"""

import random
import sys
from pathlib import Path

MAX_N = 100_000
MAX_M = 100_000
MAX_Q = 50_000

Edge = tuple[int, int]
Job = tuple[int, int, int]


def relabel(rng: random.Random, n: int, edges: list[Edge], jobs: list[Job]) -> tuple[list[Edge], list[Job]]:
    perm = list(range(1, n + 1))
    rng.shuffle(perm)
    out = [(perm[a - 1], perm[b - 1]) if rng.random() < 0.5 else (perm[b - 1], perm[a - 1]) for a, b in edges]
    rng.shuffle(out)
    return out, [(perm[u - 1], perm[v - 1], perm[w - 1]) for u, v, w in jobs]


def blobs(rng: random.Random, n: int, m: int, max_blob: int, link_double: float, span: int) -> list[Edge]:
    """Groups of 1..max_blob consecutive islands, each a cycle plus extra bridges
    inside; group k links to one of the `span` groups before it, the link doubled
    with probability link_double. Extra bridges inside groups fill up to m."""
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
        j = rng.randint(max(0, k - span), k - 1)
        a, b = rng.choice(groups[k]), rng.choice(groups[j])
        edges.append((a, b))
        if rng.random() < link_double:
            edges.append((b, a))
    assert len(edges) <= m, (len(edges), m)
    big = [g for g in groups if len(g) >= 2]
    while len(edges) < m and big:
        grp = rng.choice(big)
        a, b = rng.sample(grp, 2)
        edges.append((a, b))
    return edges


def tree_plus(rng: random.Random, n: int, doubles: int, chords: int, span: int) -> list[Edge]:
    """A random tree (island v hangs off one of the `span` islands before it), then
    `doubles` tree links doubled and `chords` short extra bridges."""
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
    return edges


def flower(rng: random.Random, n: int, max_petal: int) -> list[Edge]:
    """Island 1 in the middle; cycles through it (length 2 = a doubled link), plain
    paths hanging off it and off the petals."""
    edges: list[Edge] = []
    v = 2
    petal_nodes: list[int] = []
    while v <= n:
        size = min(rng.randint(1, max_petal), n - v + 1)
        nodes = list(range(v, v + size))
        v += size
        if rng.random() < 0.55:
            path = [1] + nodes + [1]
            petal_nodes += nodes
        else:
            anchor = 1 if not petal_nodes or rng.random() < 0.5 else rng.choice(petal_nodes)
            path = [anchor] + nodes
        edges += [(path[i], path[i + 1]) for i in range(len(path) - 1)]
    return edges


def jobs(rng: random.Random, n: int, q: int, near: int) -> list[Job]:
    out: list[Job] = []
    for _ in range(q):
        r = rng.random()
        u = rng.randint(1, n)
        if r < 0.04:
            out.append((u, u, u))
        elif r < 0.14:
            v = rng.randint(1, n)
            out.append(rng.choice([(u, u, v), (u, v, v), (u, v, u)]))
        elif r < 0.34:
            def close() -> int:
                return rng.randint(max(1, u - near), min(n, u + near))
            out.append((u, close(), close()))
        elif r < 0.40:
            out.append(rng.choice([(1, n, u), (n, u, 1), (u, 1, n)]))
        else:
            out.append((u, rng.randint(1, n), rng.randint(1, n)))
    return out


def connected(n: int, edges: list[Edge]) -> bool:
    par = list(range(n + 1))

    def find(x: int) -> int:
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x

    parts = n
    for a, b in edges:
        ra, rb = find(a), find(b)
        if ra != rb:
            par[ra] = rb
            parts -= 1
    return parts == 1


def validate(n: int, edges: list[Edge], js: list[Job], cap: int, qcap: int, doubled: bool) -> None:
    assert 2 <= n <= cap <= MAX_N
    assert n - 1 <= len(edges) <= cap <= MAX_M
    assert 1 <= len(js) <= qcap <= MAX_Q
    for a, b in edges:
        assert 1 <= a <= n and 1 <= b <= n and a != b
    for u, v, w in js:
        assert 1 <= u <= n and 1 <= v <= n and 1 <= w <= n
    assert connected(n, edges)
    pairs = [(min(a, b), max(a, b)) for a, b in edges]
    assert (len(set(pairs)) < len(pairs)) == doubled


def main() -> None:
    out = Path(sys.argv[1])
    cases: list[tuple[int, list[Edge], list[Job], int, int, bool]] = []

    def add(rng: random.Random, n: int, edges: list[Edge], q: int, near: int, cap: int, qcap: int,
            doubled: bool = True) -> None:
        e, j = relabel(rng, n, edges, jobs(rng, n, q, near))
        cases.append((n, e, j, cap, qcap, doubled))

    # --- subtask 1: N, M, Q <= 300
    cases.append((8, [(1, 2), (2, 3), (3, 1), (3, 4), (4, 5), (5, 4), (5, 6), (6, 7), (7, 5), (7, 8)],
                  [(1, 1, 1), (1, 8, 8), (8, 1, 1), (2, 4, 6), (4, 5, 6), (8, 2, 5), (4, 4, 8), (6, 6, 7)],
                  300, 300, True))
    rng = random.Random(20261205 + 921)
    add(rng, 150, blobs(rng, 150, 300, 7, 0.3, 4), 300, 5, 300, 300)
    rng = random.Random(20261205 + 922)
    add(rng, 250, tree_plus(rng, 250, 25, 20, 250), 300, 3, 300, 300)

    # --- subtask 2: N, M, Q <= 3,000
    rng = random.Random(20261205 + 924)
    add(rng, 2000, blobs(rng, 2000, 3000, 9, 0.3, 50), 3000, 20, 3000, 3000)
    rng = random.Random(20261205 + 925)
    add(rng, 1900, blobs(rng, 1900, 3000, 4, 0.2, 1), 3000, 30, 3000, 3000)          # necklace
    rng = random.Random(20261205 + 926)
    add(rng, 2400, flower(rng, 2400, 6), 3000, 10, 3000, 3000)

    # --- subtask 3: N, M <= 10^5, Q <= 5 * 10^4
    n = MAX_N
    rng = random.Random(20261205 + 927)
    chain = [(i, i + 1) for i in range(1, n)]
    chain.append((n // 2 + 1, n // 2))                                                  # one doubled link
    add(rng, n, chain, 30_000, 1000, MAX_N, MAX_Q)                                      # slow.cpp must TLE here
    rng = random.Random(20261205 + 928)
    add(rng, n, [(i, i % n + 1) for i in range(1, n + 1)], 10_000, 1000, MAX_N, MAX_Q, doubled=False)
    rng = random.Random(20261205 + 929)
    add(rng, 20_000, blobs(rng, 20_000, 28_000, 6, 0.25, 3), MAX_Q, 60, MAX_N, MAX_Q)    # necklace, deep
    rng = random.Random(20261205 + 930)
    add(rng, 15_000, tree_plus(rng, 15_000, 1500, 2500, 30), 20_000, 40, MAX_N, MAX_Q)

    assert len(cases) == 10
    for index, (n, edges, js, cap, qcap, doubled) in enumerate(cases, start=1):
        validate(n, edges, js, cap, qcap, doubled)
        lines = [f"{n} {len(edges)} {len(js)}"] + [f"{a} {b}" for a, b in edges] + [f"{u} {v} {w}" for u, v, w in js]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
