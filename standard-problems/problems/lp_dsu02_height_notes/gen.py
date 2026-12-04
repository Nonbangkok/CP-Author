#!/usr/bin/env python3
"""Testcase generator for lp_dsu02_height_notes.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N, Q <= 1,000; cases 4-6 N, Q <= 5,000; cases 7-10 N, Q <= 2 * 10^5.
Markers get hidden true heights; a note is usually true but sometimes wrong.
A wrong note that links two separate groups is recorded (nothing contradicts
it yet), so later true notes can be the ones printed CONFLICT: only the
recorded notes count. Covers N = 1, u = v (notes and questions), |w| = 10^9
and chains whose differences pass int, groups that never meet (UNKNOWN), and
chains: notes (a_1, a_2), (a_2, a_3), ... in that order, which a DSU that
always hangs u's root under v's root (no union by size) turns into one long
path, and the mirror order for the other choice. Case 7, the largest, builds a
chain over 155,001 markers before asking about its far end: a recursive find
without union by size is ~155,000 calls deep there, and the BFS-per-operation
slow.cpp must time out. Every full-size-subtask case has CONFLICT notes,
UNKNOWN and known questions, and "3 u" queries (the highest marker of u's
group, relative to u): on a marker with no recorded note (a group of one,
answer 0), inside small groups and on both ends of the long chain. Testcases must fit the harness's 6 MiB budget,
so only case 7 is full size.
"""

import random
import sys
from pathlib import Path

MAX_N = 200_000
MAX_Q = 200_000
MAX_W = 10**9

Op = tuple[int, ...]


def clip(w: int) -> int:
    return max(-MAX_W, min(MAX_W, w))


def wrong(rng: random.Random, w: int) -> int:
    """A value different from w, still within |w| <= 10^9."""
    while True:
        x = clip(w + rng.choice((-1, 1)) * rng.choice((1, 2, 7, 1000, rng.randint(1, MAX_W))))
        if x != w:
            return x


def hidden_case(rng: random.Random, n: int, q: int, p_note: float, p_wrong: float,
                pair, spread: int = MAX_W // 2, p_top: float = 0.3) -> list[Op]:
    """Notes from hidden heights in [-spread, spread] (so |true w| <= 10^9),
    wrong with probability p_wrong; questions otherwise, a fraction p_top of
    them "3 u" on any marker. pair() picks u, v."""
    h = [0] + [rng.randint(-spread, spread) for _ in range(n)]
    ops: list[Op] = []
    for _ in range(q):
        u, v = pair()
        if rng.random() < p_note:
            w = h[v] - h[u]
            ops.append((1, u, v, wrong(rng, w) if rng.random() < p_wrong else w))
        elif rng.random() < p_top:
            ops.append((3, rng.randint(1, n)))
        else:
            ops.append((2, u, v))
    return ops


def chain_case(rng: random.Random, n: int, q: int, length: int, mirror: bool,
               big: float) -> list[Op]:
    """Notes along a chain of `length` + 1 shuffled markers (small steps, a
    fraction `big` of them 10^9), the far end asked first, then a mixed tail:
    questions across the chain and outside it, true and wrong notes between
    nearby chain markers, notes among the other markers."""
    order = list(range(1, n + 1))
    rng.shuffle(order)
    chain = order[:length + 1]
    rest = order[length + 1:]
    height = {chain[0]: 0}
    ops: list[Op] = []
    for i in range(length):
        a, b = chain[i], chain[i + 1]
        if rng.random() < big:
            step = MAX_W if rng.random() < 0.8 else -MAX_W
        else:
            step = rng.randint(-999, 999)
        height[b] = height[a] + step
        ops.append((1, b, a, -step) if mirror else (1, a, b, step))
    ops.append((2, chain[0], chain[-1]))
    ops.append((2, chain[-1], chain[0]))
    ops.append((3, chain[0]))
    ops.append((3, chain[-1]))
    hr = {x: rng.randint(-999, 999) for x in rest}
    while len(ops) < q:
        r = rng.random()
        if r < 0.3:
            ops.append((2, *rng.sample(chain, 2)))
        elif r < 0.5:
            i = rng.randrange(length)
            j = min(length, i + rng.randint(1, 50))
            u, v = chain[i], chain[j]
            w = height[v] - height[u]
            if abs(w) <= MAX_W and rng.random() < 0.3:
                ops.append((1, u, v, w))
            else:
                ops.append((1, u, v, wrong(rng, clip(w))))                  # out of range = wrong anyway
        elif r < 0.65 and len(rest) >= 2:
            u, v = rng.sample(rest, 2)
            w = hr[v] - hr[u]
            ops.append((1, u, v, w if rng.random() < 0.8 else wrong(rng, w)))
        elif r < 0.8 and rest:
            ops.append((2, rng.choice(rest), rng.choice(rest + chain[:100])))
        elif r < 0.83 and rest:
            ops.append((1, rng.choice(rest), rng.choice(chain), rng.randint(-999, 999)))
        elif r < 0.88:
            x = rng.choice(chain)
            ops.append((1, x, x, 0 if rng.random() < 0.5 else rng.randint(1, 9)))
        elif r < 0.92:
            x = rng.randint(1, n)
            ops.append((2, x, x))
        elif r < 0.96:
            ops.append((3, rng.choice(chain)))
        else:
            ops.append((3, rng.choice(rest) if rest else rng.choice(chain)))
    return ops[:q]


def validate(n: int, ops: list[Op], cap: int) -> None:
    assert 1 <= n <= cap <= MAX_N and 1 <= len(ops) <= cap
    asked = False
    for op in ops:
        assert 1 <= op[1] <= n
        if op[0] == 3:
            assert len(op) == 2
            asked = True
            continue
        assert 1 <= op[2] <= n
        if op[0] == 1:
            assert len(op) == 4 and -MAX_W <= op[3] <= MAX_W
        else:
            assert op[0] == 2 and len(op) == 3
            asked = True
    assert asked


def main() -> None:
    out = Path(sys.argv[1])
    cases: list[tuple[int, list[Op], int]] = []

    # --- subtask 1: N, Q <= 1,000
    cases.append((1, [(3, 1), (2, 1, 1), (1, 1, 1, 0), (1, 1, 1, 7), (2, 1, 1), (3, 1), (1, 1, 1, -3)], 1000))
    rng = random.Random(20261204 + 921)
    n = 300
    cases.append((n, hidden_case(rng, n, 1000, 0.6, 0.3, lambda: rng.sample(range(1, n + 1), 2)), 1000))
    rng = random.Random(20261204 + 922)
    n = 1000

    def small_blocks() -> tuple[int, int]:                                   # groups of 10, u = v sometimes
        b = rng.randrange(n // 10) * 10
        return b + rng.randint(1, 10), b + rng.randint(1, 10)
    ops = [(1, i, i + 1, MAX_W) for i in range(1, 8)]                        # h[8] - h[1] = 7 * 10^9
    ops += [(2, 1, 8), (2, 8, 1), (1, 1, 8, -MAX_W), (2, 2, 9), (3, 1), (3, 8), (3, 4), (3, 9)]
    ops += hidden_case(rng, n, 1000 - len(ops), 0.5, 0.4, small_blocks)
    cases.append((n, ops, 1000))

    # --- subtask 2: N, Q <= 5,000
    rng = random.Random(20261204 + 924)
    n = 1500
    cases.append((n, hidden_case(rng, n, 5000, 0.55, 0.25, lambda: rng.sample(range(1, n + 1), 2)), 5000))
    rng = random.Random(20261204 + 925)
    n = 5000
    cases.append((n, chain_case(rng, n, 5000, 3500, False, 0.05), 5000))
    rng = random.Random(20261204 + 926)

    n = 1000

    def big_blocks() -> tuple[int, int]:                                     # 10 groups of 100
        b = rng.randrange(10) * 100
        return b + rng.randint(1, 100), b + rng.randint(1, 100)
    cases.append((n, hidden_case(rng, n, 5000, 0.6, 0.5, big_blocks), 5000))

    # --- subtask 3: N, Q <= 2 * 10^5
    rng = random.Random(20261204 + 927)
    n = MAX_N
    cases.append((n, chain_case(rng, n, 180_000, 155_000, False, 0.01), MAX_Q))  # slow.cpp must TLE here
    rng = random.Random(20261204 + 928)
    n = 20_000
    cases.append((n, chain_case(rng, n, 20_000, 15_000, True, 0.02), MAX_Q))
    rng = random.Random(20261204 + 929)
    n = 6000
    cases.append((n, hidden_case(rng, n, 20_000, 0.55, 0.25, lambda: rng.sample(range(1, n + 1), 2)), MAX_Q))
    rng = random.Random(20261204 + 930)
    n = 8000

    def hubs() -> tuple[int, int]:                                           # 4 big groups, notes from 50 hubs
        b = rng.randrange(4) * 2000
        return b + rng.randint(1, 50), b + rng.randint(1, 2000)
    cases.append((n, hidden_case(rng, n, 20_000, 0.6, 0.4, hubs), MAX_Q))

    assert len(cases) == 10
    for index, (n, ops, cap) in enumerate(cases, start=1):
        validate(n, ops, cap)
        lines = [f"{n} {len(ops)}"] + [" ".join(map(str, op)) for op in ops]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
