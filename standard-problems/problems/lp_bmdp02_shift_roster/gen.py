#!/usr/bin/env python3
"""Testcase generator for lp_bmdp02_shift_roster.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N <= 6; cases 4-6 N <= 9; cases 7-10 N <= 16. Covers N = 1, every
cost 10^6 (the largest answer, N * 10^6), all costs 0, a cheap hidden
assignment where each person's cheapest shift is a trap (greedy row by row
fails), and random matrices. slow.cpp tries all N! assignments: case 6
(N = 9, 362,880 assignments) is its heaviest before subtask 3, and case 7
(N = 16, 2 * 10^13) must time out.
"""

import random
import sys
from pathlib import Path

MAX_N = 16
MAX_C = 10**6

Matrix = list[list[int]]


def random_matrix(rng: random.Random, n: int, lo: int, hi: int) -> Matrix:
    return [[rng.randint(lo, hi) for _ in range(n)] for _ in range(n)]


def trap(rng: random.Random, n: int) -> Matrix:
    """A hidden assignment costs 100..200 per person, every person also has
    one decoy shift even cheaper (0..50) that clashes with someone else's
    decoy, and everything else is expensive."""
    c = random_matrix(rng, n, MAX_C // 2, MAX_C)
    perm = list(range(n))
    rng.shuffle(perm)
    for i in range(n):
        c[i][perm[i]] = rng.randint(100, 200)
    decoys = rng.sample(range(n), max(1, n // 3))
    for i in range(n):
        j = decoys[i % len(decoys)]
        if j != perm[i]:
            c[i][j] = rng.randint(0, 50)
    return c


def main() -> None:
    out = Path(sys.argv[1])
    cases: list[tuple[Matrix, int]] = []

    # --- subtask 1: N <= 6
    cases.append(([[MAX_C]], 6))
    rng = random.Random(20261204 + 611)
    cases.append((random_matrix(rng, 4, 0, 9), 6))
    rng = random.Random(20261204 + 612)
    cases.append((trap(rng, 6), 6))

    # --- subtask 2: N <= 9
    cases.append(([[0] * 7 for _ in range(7)], 9))
    rng = random.Random(20261204 + 613)
    cases.append((trap(rng, 9), 9))
    rng = random.Random(20261204 + 614)
    cases.append((random_matrix(rng, 9, 0, MAX_C), 9))

    # --- subtask 3: N <= 16
    rng = random.Random(20261204 + 615)
    cases.append((random_matrix(rng, MAX_N, 0, MAX_C), MAX_N))        # slow.cpp must TLE here
    cases.append(([[MAX_C] * MAX_N for _ in range(MAX_N)], MAX_N))
    rng = random.Random(20261204 + 616)
    cases.append((trap(rng, MAX_N), MAX_N))
    rng = random.Random(20261204 + 617)
    cases.append((random_matrix(rng, 15, 0, 1000), MAX_N))

    assert len(cases) == 10
    for index, (c, cap) in enumerate(cases, start=1):
        n = len(c)
        assert 1 <= n <= cap <= MAX_N
        assert all(len(row) == n and all(0 <= x <= MAX_C for x in row) for row in c)
        lines = [str(n)] + [" ".join(map(str, row)) for row in c]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
