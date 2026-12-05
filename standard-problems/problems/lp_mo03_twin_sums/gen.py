#!/usr/bin/env python3
"""Testcase generator for lp_mo03_twin_sums (Twin Sums).

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N, Q <= 1,000; cases 4-6 N, Q <= 10^4; cases 7-10 N, Q <= 10^5.
Weights 1..10^6, 2 <= S <= 2*10^6. Covers every [l, r] of a small shelf, an
even S with many packs of weight S / 2 (a pack must not pair with itself),
partners outside 1..10^6 (S - x <= 0 and S - x > 10^6), S = 2 and
S = 2*10^6, l = r, the full range, and an order that makes the left pointer
of Mo's algorithm jump across a whole block on every question. Case 8 has
N = 10^5 packs of one weight with S = 2x, so the whole shelf holds
C(10^5, 2) = 4,999,950,000 pairs: the answer needs 64 bits.
Case 7 (the largest) has N = Q = 10^5 and random ranges (average length about
N / 3): the count-each-range slow.cpp needs about 3 * 10^9 steps and must time
out. Testcases must fit the harness's 6 MiB budget, so only case 7 is full
size.
"""

import random
import sys
from pathlib import Path

MAX_N = 100_000
MAX_Q = 100_000
MAX_A = 1_000_000
MAX_S = 2_000_000

Case = tuple[int, list[int], list[tuple[int, int]]]


def rand_queries(rng: random.Random, n: int, q: int) -> list[tuple[int, int]]:
    out = []
    for _ in range(q):
        t = rng.random()
        if t < 0.05:
            l = rng.randint(1, n)
            out.append((l, l))                                  # one pack
        elif t < 0.08:
            out.append((1, n))                                  # whole shelf
        elif t < 0.25:
            ln = rng.randint(1, min(n, 50))                     # short range
            l = rng.randint(1, n - ln + 1)
            out.append((l, l + ln - 1))
        else:
            l, r = sorted((rng.randint(1, n), rng.randint(1, n)))
            out.append((l, r))
    return out


def hand() -> Case:
    a = [3, 7, 5, 5, 2, 8, 7, 5, 10, 1, 9, 5]
    n = len(a)
    return 10, a, [(l, r) for l in range(1, n + 1) for r in range(l, n + 1)]


def halves(seed: int, n: int, q: int, s: int) -> Case:
    """Mostly packs of weight S / 2 (S even): pairs among themselves only."""
    rng = random.Random(seed)
    a = [s // 2 if rng.random() < 0.7 else rng.randint(1, min(s - 1, MAX_A)) for _ in range(n)]
    return s, a, rand_queries(rng, n, q)


def rand_case(seed: int, n: int, q: int, s: int, lo: int, hi: int) -> Case:
    rng = random.Random(seed)
    return s, [rng.randint(lo, hi) for _ in range(n)], rand_queries(rng, n, q)


def edges(seed: int, n: int, q: int) -> Case:
    """S = 2*10^6: only 10^6 + 10^6 works; packs near 10^6 have partners just
    above 10^6, small packs partners far above it."""
    rng = random.Random(seed)
    a = [rng.choice((MAX_A, MAX_A, MAX_A - 1, MAX_A - 2, 1, 2, rng.randint(1, MAX_A))) for _ in range(n)]
    return MAX_S, a, rand_queries(rng, n, q)


def tiny_s(seed: int, n: int, q: int) -> Case:
    """S = 2: only 1 + 1 works; every pack heavier than 1 has S - x <= 0."""
    rng = random.Random(seed)
    a = [1 if rng.random() < 0.5 else rng.randint(2, 30) for _ in range(n)]
    return 2, a, rand_queries(rng, n, q)


def one_weight(seed: int, n: int, q: int) -> Case:
    rng = random.Random(seed)
    queries = [(1, n), (2, n), (1, n - 1)] + rand_queries(rng, n, q - 3)
    return 14, [7] * n, queries


def anti_mo(seed: int, n: int, q: int, s: int, hi: int) -> Case:
    """Inside each block of width n / sqrt(q), l alternates between the block's
    first and last pack and r is random: Mo's left pointer crosses the whole
    block on every question."""
    rng = random.Random(seed)
    a = [rng.randint(1, hi) for _ in range(n)]
    width = max(1, int(n / q ** 0.5))
    blocks = (n + width - 1) // width
    per = q // blocks + 1
    queries: list[tuple[int, int]] = []
    for blk in range(blocks):
        first, last = blk * width + 1, min(n, (blk + 1) * width)
        for j in range(per):
            l = first if j % 2 == 0 else last
            queries.append((l, rng.randint(l, n)))
    rng.shuffle(queries)
    return s, a, queries[:q]


def validate(case: Case, cap: int) -> None:
    s, a, queries = case
    n = len(a)
    assert 1 <= n <= min(cap, MAX_N) and 1 <= len(queries) <= min(cap, MAX_Q)
    assert 2 <= s <= MAX_S
    assert all(1 <= x <= MAX_A for x in a)
    assert all(1 <= l <= r <= n for l, r in queries)


def main() -> None:
    out = Path(sys.argv[1])
    seed = 20261205 + 600
    cases: list[tuple[Case, int]] = []

    # --- subtask 1: N, Q <= 1,000
    cases.append((hand(), 1000))
    cases.append((halves(seed + 1, 1000, 1000, 40), 1000))
    cases.append((tiny_s(seed + 2, 1000, 1000), 1000))

    # --- subtask 2: N, Q <= 10^4
    cases.append((rand_case(seed + 3, 10_000, 10_000, 101, 1, 100), 10_000))
    cases.append((edges(seed + 4, 10_000, 10_000), 10_000))
    cases.append((rand_case(seed + 5, 10_000, 10_000, 1_000_001, 1, MAX_A), 10_000))

    # --- subtask 3: full
    cases.append((rand_case(seed + 6, MAX_N, MAX_Q, 1000, 1, 999), MAX_N))  # slow.cpp must TLE here
    cases.append((one_weight(seed + 7, MAX_N, 1000), MAX_N))
    cases.append((anti_mo(seed + 8, MAX_N, 30_000, 5000, 4999), MAX_N))
    cases.append((halves(seed + 9, 50_000, 20_000, 1_500_000), MAX_N))

    assert len(cases) == 10
    for index, (case, cap) in enumerate(cases, start=1):
        validate(case, cap)
        s, a, queries = case
        lines = [f"{len(a)} {len(queries)} {s}", " ".join(map(str, a))]
        lines += [f"{l} {r}" for l, r in queries]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
