#!/usr/bin/env python3
"""Testcase generator for lp_topo03_endless_walks.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N, M <= 300; cases 4-6 N, M <= 5,000; cases 7-10 N, M <= 2 * 10^5.
The "mixed" graphs have three kinds of halls: cycle halls, upstream halls that
can ride into a cycle (some also have walkways to dead-end halls), and
dead-end halls whose walkways only point forward among themselves (some are
reached FROM a cycle, the trap for "whatever Kahn leaves over"). Covers N = 1,
one big cycle (answer -1), pure DAGs, uniform random graphs, a deep DAG whose
far end holds a cycle, and (case 7, the largest case) one chain through all
200,000 halls plus one shortcut, M = 200,000 (answer 0 199999): the
O(N (N + M)) slow.cpp must time out there and a recursive DFS would be
200,000 calls deep. Testcases must fit the harness's 6 MiB budget, so only
case 7 is full size.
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


class Builder:
    def __init__(self) -> None:
        self.edges: list[Edge] = []
        self.seen: set[Edge] = set()

    def add(self, a: int, b: int) -> bool:
        if a == b or (a, b) in self.seen:
            return False
        self.seen.add((a, b))
        self.edges.append((a, b))
        return True


def mixed(rng: random.Random, n: int, m: int, cycle_halls: int, upstream: int,
          max_cycle: int, span: int) -> list[Edge]:
    """Halls 1..c on cycles, c+1..c+u upstream, the rest dead-end (forward only)."""
    g = Builder()
    c, u = cycle_halls, upstream
    start = 1
    while start <= c:                                      # cut 1..c into cycles
        length = min(rng.randint(2, max_cycle), c - start + 1)
        if length == 1:                                    # a lone hall joins the previous cycle's tail
            g.add(start, start - 1)
            g.add(start - 1, start)
            break
        for i in range(length):
            g.add(start + i, start + (i + 1) % length)
        start += length
    for v in range(c + 1, c + u + 1):                      # each upstream hall reaches a cycle
        g.add(v, rng.randint(1, v - 1))
    dead = list(range(c + u + 1, n + 1))
    while len(g.edges) < m:
        kind = rng.random()
        if kind < 0.6 and len(dead) >= 2:                  # dead -> later dead
            i = rng.randrange(len(dead) - 1)
            j = rng.randint(i + 1, min(len(dead) - 1, i + span))
            g.add(dead[i], dead[j])
        elif kind < 0.8 and dead:                          # cycle or upstream -> dead
            g.add(rng.randint(1, c + u), rng.choice(dead))
        else:                                              # anything among cycle and upstream halls
            g.add(rng.randint(1, c + u), rng.randint(1, c + u))
    return g.edges


def random_graph(rng: random.Random, n: int, m: int) -> list[Edge]:
    g = Builder()
    while len(g.edges) < m:
        g.add(rng.randint(1, n), rng.randint(1, n))
    return g.edges


def forward_dag(rng: random.Random, n: int, m: int, span: int) -> list[Edge]:
    g = Builder()
    for i in range(1, n):                                  # a spine keeps the DAG deep
        if rng.random() < 0.5:
            g.add(i, i + 1)
    while len(g.edges) < m:
        a = rng.randint(1, n - 1)
        g.add(a, rng.randint(a + 1, min(n, a + span)))
    return g.edges


def validate(n: int, edges: list[Edge], cap: int) -> None:
    assert 1 <= n <= cap <= MAX_N
    assert 0 <= len(edges) <= cap <= MAX_M
    assert len(set(edges)) == len(edges)
    for a, b in edges:
        assert 1 <= a <= n and 1 <= b <= n and a != b


def main() -> None:
    out = Path(sys.argv[1])
    cases: list[tuple[int, list[Edge], int]] = []

    # --- subtask 1: N, M <= 300
    cases.append((1, [], 300))                                               # 0 0
    rng = random.Random(20261204 + 441)
    cases.append((300, relabel(rng, 300, [(i, i % 300 + 1) for i in range(1, 301)]), 300))  # 300 -1
    rng = random.Random(20261204 + 442)
    cases.append((300, relabel(rng, 300, mixed(rng, 300, 300, 30, 70, 6, 8)), 300))

    # --- subtask 2: N, M <= 5,000
    rng = random.Random(20261204 + 444)
    cases.append((5000, relabel(rng, 5000, forward_dag(rng, 5000, 5000, 5)), 5000))  # 0 L
    rng = random.Random(20261204 + 445)
    cases.append((5000, relabel(rng, 5000, mixed(rng, 5000, 5000, 400, 1600, 40, 6)), 5000))
    rng = random.Random(20261204 + 446)
    cases.append((5000, relabel(rng, 5000, random_graph(rng, 5000, 5000)), 5000))

    # --- subtask 3: N, M <= 2 * 10^5
    rng = random.Random(20261204 + 447)
    n = MAX_N
    edges = [(i, i + 1) for i in range(1, n)] + [(n // 2, n // 2 + 2)]       # M = 2 * 10^5, answer 0 199999
    cases.append((n, relabel(rng, n, edges), MAX_N))                         # slow.cpp must TLE here
    rng = random.Random(20261204 + 448)
    cases.append((80000, relabel(rng, 80000, mixed(rng, 80000, 80000, 5000, 25000, 500, 4)), MAX_N))
    rng = random.Random(20261204 + 449)
    cases.append((80000, relabel(rng, 80000, random_graph(rng, 80000, 80000)), MAX_N))
    rng = random.Random(20261204 + 450)
    n = 60000
    edges = forward_dag(rng, n, 79959, 3)
    edges += [(i, i + 1) for i in range(n - 40, n)] + [(n, n - 40)]          # a 41-hall cycle at the far end
    edges = list(dict.fromkeys(edges))
    cases.append((n, relabel(rng, n, edges), MAX_N))

    assert len(cases) == 10
    for index, (n, edges, cap) in enumerate(cases, start=1):
        validate(n, edges, cap)
        lines = [f"{n} {len(edges)}"] + [f"{a} {b}" for a, b in edges]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
