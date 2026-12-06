#!/usr/bin/env python3
"""Testcase generator for lp_scc02_treasure_walk.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N, M <= 300; cases 4-6 N, M <= 3,000; cases 7-10 N, M <= 10^5.
"Clustered" graphs plant the districts (groups with a cycle through all their
members, roads between groups only point forward in a hidden order, about 30%
of the groups have no way out) and put exits on few spots, so many starts can
reach a rich group with no exit behind it and a poorer one with an exit: the
answer must follow the exit, not the treasure. Every subtask has repeated trails
and trails from a spot to itself. Case 7 (the first of the last subtask) is
one cycle through all 10^5 spots with one exit and a total above 2^31, so the
O(N (N + M)) slow.cpp must time out there, a recursive DFS would be 10^5 calls
deep, and a 32-bit total overflows. Case 8 is a one-way chain through 10^5
spots whose only exits are near the far end. N, M stop at 10^5 because every
start prints a line: two full-size cases already use most of the 6 MiB
testcase budget.
"""

import random
import sys
from pathlib import Path

MAX_N = 100_000
MAX_M = 100_000
MAX_R = 1_000_000

Edge = tuple[int, int]


def relabel(rng: random.Random, n: int, edges: list[Edge], exits: list[int],
            rew: list[int]) -> tuple[list[Edge], list[int], list[int]]:
    perm = list(range(1, n + 1))
    rng.shuffle(perm)
    out = [(perm[a - 1], perm[b - 1]) for a, b in edges]
    rng.shuffle(out)
    new_rew = [0] * n
    for v in range(1, n + 1):
        new_rew[perm[v - 1] - 1] = rew[v - 1]
    new_exits = [perm[e - 1] for e in exits]
    rng.shuffle(new_exits)
    return out, new_exits, new_rew


def clustered(rng: random.Random, n: int, m: int, max_group: int, span: int,
              forward_share: float) -> list[Edge]:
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
    senders = [k for k in range(len(groups) - 1) if rng.random() < 0.7]
    gid = {}
    for k, grp in enumerate(groups):
        for x in grp:
            gid[x] = k
    while len(edges) < m:
        r = rng.random()
        if r < forward_share and senders:
            k = rng.choice(senders)
            j = rng.randint(k + 1, min(len(groups) - 1, k + span))
            edges.append((rng.choice(groups[k]), rng.choice(groups[j])))
        elif r < forward_share + 0.08 and edges:
            edges.append(rng.choice(edges))
        elif r < forward_share + 0.14:
            x = rng.randint(1, n)
            edges.append((x, x))
        else:
            grp = groups[gid[rng.randint(1, n)]]
            edges.append((rng.choice(grp), rng.choice(grp)))
    return edges


def random_graph(rng: random.Random, n: int, m: int) -> list[Edge]:
    return [(rng.randint(1, n), rng.randint(1, n)) for _ in range(m)]


def pick_exits(rng: random.Random, n: int, share: float) -> list[int]:
    exits = [v for v in range(1, n + 1) if rng.random() < share]
    return exits or [rng.randint(1, n)]


def validate(n: int, edges: list[Edge], exits: list[int], rew: list[int], cap: int) -> None:
    assert 1 <= n <= cap <= MAX_N
    assert 0 <= len(edges) <= cap <= MAX_M
    assert 1 <= len(exits) <= n and len(set(exits)) == len(exits)
    assert all(1 <= e <= n for e in exits)
    assert len(rew) == n and all(0 <= x <= MAX_R for x in rew)
    for a, b in edges:
        assert 1 <= a <= n and 1 <= b <= n


def main() -> None:
    out = Path(sys.argv[1])
    cases = []

    def add(rng, n, edges, exits, rew, cap):
        cases.append((n, *relabel(rng, n, edges, exits, rew), cap))

    # --- subtask 1: N, M <= 300
    rng = random.Random(20261205 + 821)
    add(rng, 1, [(1, 1)], [1], [7], 300)                                       # 7
    rng = random.Random(20261205 + 822)
    n = 150
    add(rng, n, clustered(rng, n, 300, 10, 4, 0.6), pick_exits(rng, n, 0.04),
        [rng.randint(0, MAX_R) for _ in range(n)], 300)
    rng = random.Random(20261205 + 823)
    n = 300
    add(rng, n, random_graph(rng, n, 300), pick_exits(rng, n, 0.01),
        [rng.randint(0, 100) for _ in range(n)], 300)

    # --- subtask 2: N, M <= 3,000
    rng = random.Random(20261205 + 824)
    n = 1600
    add(rng, n, clustered(rng, n, 3000, 6, 3, 0.6), pick_exits(rng, n, 0.02),
        [rng.randint(0, MAX_R) for _ in range(n)], 3000)
    rng = random.Random(20261205 + 825)
    n = 2000
    add(rng, n, clustered(rng, n, 3000, 300, 2, 0.5), pick_exits(rng, n, 0.002),
        [rng.randint(0, MAX_R) for _ in range(n)], 3000)
    rng = random.Random(20261205 + 826)
    n = 3000
    add(rng, n, random_graph(rng, n, 3000), pick_exits(rng, n, 0.01),
        [rng.choice([0, rng.randint(0, MAX_R)]) for _ in range(n)], 3000)

    # --- subtask 3: N, M <= 10^5
    rng = random.Random(20261205 + 827)
    n = MAX_N
    add(rng, n, [(i, i % n + 1) for i in range(1, n + 1)], [rng.randint(1, n)],
        [rng.randint(0, 100_000) for _ in range(n)], MAX_N)                  # slow.cpp must TLE here
    rng = random.Random(20261205 + 828)
    add(rng, n, [(i, i + 1) for i in range(1, n)] + [(n, n)], [n, n - 3, n - 50],
        [rng.randint(0, 1000) for _ in range(n)], MAX_N)
    rng = random.Random(20261205 + 829)
    n = 4000
    add(rng, n, clustered(rng, n, 7000, 25, 5, 0.6), pick_exits(rng, n, 0.01),
        [rng.randint(0, MAX_R) for _ in range(n)], MAX_N)
    rng = random.Random(20261205 + 830)
    n = 4000
    add(rng, n, clustered(rng, n, 6000, 3, 8, 0.75), pick_exits(rng, n, 0.003),
        [rng.randint(0, MAX_R) for _ in range(n)], MAX_N)

    assert len(cases) == 10
    for index, (n, edges, exits, rew, cap) in enumerate(cases, start=1):
        validate(n, edges, exits, rew, cap)
        lines = [f"{n} {len(edges)} {len(exits)}", " ".join(map(str, rew)), " ".join(map(str, exits))]
        lines += [f"{a} {b}" for a, b in edges]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
