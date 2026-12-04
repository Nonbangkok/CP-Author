#!/usr/bin/env python3
"""Testcase generator for lp_bmdp01_delivery_loop.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N <= 6; cases 4-6 N <= 9; cases 7-10 N <= 14. Covers N = 2, every
distance 10^6 (the largest answer, N * 10^6), a cheap hidden loop among
expensive roads (a nearest-shop greedy walks into the expensive ones), roads
cheap in one direction and expensive in the other (the answer is far from
the reverse loop), and random matrices. slow.cpp tries all (N-1)! orders:
case 6 (N = 9, 40,320 orders) is its heaviest before subtask 3, and case 7
(N = 14, 6.2 * 10^9 orders) must time out.
"""

import random
import sys
from pathlib import Path

MAX_N = 14
MAX_D = 10**6

Matrix = list[list[int]]


def random_matrix(rng: random.Random, n: int, lo: int, hi: int) -> Matrix:
    return [[0 if i == j else rng.randint(lo, hi) for j in range(n)] for i in range(n)]


def hidden_loop(rng: random.Random, n: int) -> Matrix:
    """Expensive roads everywhere except along one random loop through all
    shops, plus a few cheap decoys that lead into expensive dead ends."""
    d = random_matrix(rng, n, MAX_D // 2, MAX_D)
    order = list(range(n))
    rng.shuffle(order)
    for k in range(n):
        d[order[k]][order[(k + 1) % n]] = rng.randint(1, 50)
    for _ in range(n):
        i, j = rng.sample(range(n), 2)
        d[i][j] = min(d[i][j], rng.randint(1, 5))
    return d


def one_way(rng: random.Random, n: int) -> Matrix:
    """Cheap when going to a higher shop number, expensive going down."""
    return [[0 if i == j else (rng.randint(1, 100) if i < j else rng.randint(10**5, MAX_D))
             for j in range(n)] for i in range(n)]


def main() -> None:
    out = Path(sys.argv[1])
    cases: list[tuple[Matrix, int]] = []

    # --- subtask 1: N <= 6
    cases.append(([[0, 1], [MAX_D, 0]], 6))
    rng = random.Random(20261204 + 601)
    cases.append((random_matrix(rng, 5, 1, 20), 6))
    rng = random.Random(20261204 + 602)
    cases.append((hidden_loop(rng, 6), 6))

    # --- subtask 2: N <= 9
    rng = random.Random(20261204 + 603)
    cases.append((one_way(rng, 8), 9))
    cases.append(([[0 if i == j else MAX_D for j in range(9)] for i in range(9)], 9))
    rng = random.Random(20261204 + 604)
    cases.append((random_matrix(rng, 9, 1, MAX_D), 9))

    # --- subtask 3: N <= 14
    rng = random.Random(20261204 + 605)
    cases.append((random_matrix(rng, MAX_N, 1, MAX_D), MAX_N))         # slow.cpp must TLE here
    cases.append(([[0 if i == j else MAX_D for j in range(MAX_N)] for i in range(MAX_N)], MAX_N))
    rng = random.Random(20261204 + 606)
    cases.append((hidden_loop(rng, MAX_N), MAX_N))
    rng = random.Random(20261204 + 607)
    cases.append((one_way(rng, 13), MAX_N))

    assert len(cases) == 10
    for index, (d, cap) in enumerate(cases, start=1):
        n = len(d)
        assert 2 <= n <= cap <= MAX_N
        for i in range(n):
            assert len(d[i]) == n and d[i][i] == 0
            assert all(1 <= d[i][j] <= MAX_D for j in range(n) if j != i)
        lines = [str(n)] + [" ".join(map(str, row)) for row in d]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
