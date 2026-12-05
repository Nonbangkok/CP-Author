#!/usr/bin/env python3
"""Testcase generator for lp_dsu01_island_census.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N, Q <= 1,000; cases 4-6 N, Q <= 5,000; cases 7-10 N, Q <= 2 * 10^5.
Covers N = 1, bridges inside a group that is already joined (nothing changes),
populations of 10^9 (a group's total passes int with three islands), and
chains: bridges (a_1, a_2), (a_2, a_3), ... in that order, which a DSU that
always hangs u's root under v's root (no union by size) turns into one long
path, and the mirror order (a_2, a_1), (a_3, a_2), ... for the other choice.
Case 7, the largest, builds a chain over 190,001 islands before asking about
its far end: a recursive find without union by size is ~190,000 calls deep
there, and the BFS-per-query slow.cpp must time out. Every full-size-subtask
case mixes merges, repeated bridges and both query types. Testcases must fit
the harness's 6 MiB budget, so only case 7 is full size.
"""

import random
import sys
from pathlib import Path

MAX_N = 200_000
MAX_Q = 200_000
MAX_P = 10**9

Op = tuple[int, ...]


def pops(rng: random.Random, n: int, small: int, big_count: int) -> list[int]:
    """Mostly small populations (keeps the files small) plus big_count islands of 10^9."""
    p = [rng.randint(0, small) for _ in range(n)]
    for i in rng.sample(range(n), min(n, big_count)):
        p[i] = MAX_P
    return p


def random_ops(rng: random.Random, n: int, q: int, w_bridge: int, w_size: int, w_count: int,
               pick=None) -> list[Op]:
    """q operations with the given weights; pick() chooses a bridge's two islands."""
    ops: list[Op] = []
    for _ in range(q):
        t = rng.choices((1, 2, 3), weights=(w_bridge, w_size, w_count))[0]
        if t == 1:
            u, v = pick() if pick else rng.sample(range(1, n + 1), 2)
            ops.append((1, u, v))
        elif t == 2:
            ops.append((2, rng.randint(1, n)))
        else:
            ops.append((3,))
    return ops


def chain_case(rng: random.Random, n: int, q: int, length: int, mirror: bool,
               count_every: int) -> list[Op]:
    """A chain over `length` + 1 shuffled islands (type 3 queries sprinkled in),
    then the far end is asked about first, then a mixed tail."""
    order = list(range(1, n + 1))
    rng.shuffle(order)
    ops: list[Op] = []
    for i in range(length):
        a, b = order[i], order[i + 1]
        ops.append((1, b, a) if mirror else (1, a, b))
        if i % count_every == count_every - 1:
            ops.append((3,))
    chain = order[:length + 1]
    rest = order[length + 1:]
    ops.append((2, chain[0]))
    ops.append((2, chain[-1]))
    while len(ops) < q:
        r = rng.random()
        if r < 0.35:
            ops.append((2, rng.choice(chain)))
        elif r < 0.5:
            ops.append((1, *rng.sample(chain, 2)))                       # inside the chain: no change
        elif r < 0.7 and len(rest) >= 2:
            ops.append((1, *rng.sample(rest, 2)))
        elif r < 0.8 and rest:
            ops.append((2, rng.choice(rest)))
        elif r < 0.85 and rest:
            ops.append((1, rng.choice(rest), rng.choice(chain)))
        else:
            ops.append((3,))
    return ops[:q]


def blocks_case(rng: random.Random, n: int, q: int, k: int) -> list[Op]:
    """Join islands into k big groups, then many repeated bridges inside groups,
    queries, and a few merges between groups."""
    labels = list(range(1, n + 1))
    rng.shuffle(labels)
    groups = [labels[i::k] for i in range(k)]
    ops: list[Op] = []
    for g in groups:
        for i in range(1, len(g)):
            ops.append((1, g[i], g[rng.randrange(i)]))
    rng.shuffle(ops)                                                      # merges in random order
    ops = ops[: q // 2]
    while len(ops) < q:
        r = rng.random()
        if r < 0.4:
            g = rng.choice(groups)
            ops.append((1, *rng.sample(g, 2)))
        elif r < 0.75:
            ops.append((2, rng.randint(1, n)))
        elif r < 0.78:
            ops.append((1, rng.randint(1, n), rng.randint(1, n)))
            if ops[-1][1] == ops[-1][2]:
                ops.pop()
        else:
            ops.append((3,))
    return ops


def validate(n: int, p: list[int], ops: list[Op], cap: int) -> None:
    assert 1 <= n <= cap <= MAX_N and 1 <= len(ops) <= cap
    assert len(p) == n and all(0 <= x <= MAX_P for x in p)
    asked = False
    for op in ops:
        if op[0] == 1:
            assert len(op) == 3 and 1 <= op[1] <= n and 1 <= op[2] <= n and op[1] != op[2]
        elif op[0] == 2:
            assert len(op) == 2 and 1 <= op[1] <= n
            asked = True
        else:
            assert op == (3,)
            asked = True
    assert asked


def main() -> None:
    out = Path(sys.argv[1])
    cases: list[tuple[int, list[int], list[Op], int]] = []

    # --- subtask 1: N, Q <= 1,000
    cases.append((1, [MAX_P], [(3,), (2, 1), (3,), (2, 1)], 1000))
    rng = random.Random(20261204 + 901)
    n = 1000
    cases.append((n, [rng.randint(0, MAX_P) for _ in range(n)],
                  random_ops(rng, n, 1000, 45, 35, 20), 1000))
    rng = random.Random(20261204 + 902)
    p = [MAX_P if rng.random() < 0.8 else 0 for _ in range(n)]
    cases.append((n, p, chain_case(rng, n, 1000, 600, False, 50), 1000))

    # --- subtask 2: N, Q <= 5,000
    rng = random.Random(20261204 + 904)
    n = 5000
    cases.append((n, pops(rng, n, MAX_P, 0), random_ops(rng, n, 5000, 40, 40, 20), 5000))
    rng = random.Random(20261204 + 905)
    cases.append((n, pops(rng, n, 10**6, 200), chain_case(rng, n, 5000, 3500, True, 20), 5000))
    rng = random.Random(20261204 + 906)
    p = [0 if rng.random() < 0.3 else rng.randint(1, MAX_P) for _ in range(n)]
    cases.append((n, p, blocks_case(rng, n, 5000, 5), 5000))

    # --- subtask 3: N, Q <= 2 * 10^5
    rng = random.Random(20261204 + 907)
    n = MAX_N
    cases.append((n, pops(rng, n, 99, 2000),
                  chain_case(rng, n, MAX_Q, 190_000, False, 95), MAX_Q))     # slow.cpp must TLE here
    rng = random.Random(20261204 + 908)
    n = 20_000
    cases.append((n, pops(rng, n, 999, 500), chain_case(rng, n, 20_000, 15_000, True, 30), MAX_Q))
    rng = random.Random(20261204 + 909)
    cases.append((n, pops(rng, n, 10**6, 300), random_ops(rng, n, 20_000, 50, 30, 20), MAX_Q))
    rng = random.Random(20261204 + 910)
    cases.append((n, [MAX_P] * n, blocks_case(rng, n, 20_000, 3), MAX_Q))

    assert len(cases) == 10
    for index, (n, p, ops, cap) in enumerate(cases, start=1):
        validate(n, p, ops, cap)
        lines = [f"{n} {len(ops)}", " ".join(map(str, p))] + [" ".join(map(str, op)) for op in ops]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
