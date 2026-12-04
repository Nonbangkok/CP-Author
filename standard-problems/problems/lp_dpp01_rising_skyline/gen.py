#!/usr/bin/env python3
"""Testcase generator for lp_dpp01_rising_skyline.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N <= 500; cases 4-6 N <= 5,000; cases 7-10 N <= 3 * 10^5.
Covers N = 1, a strictly decreasing street (answer 1), many equal heights
(the strict / lower_bound trap: a non-decreasing street whose answer is the
number of distinct heights, and 3 * 10^5 heights from 1..100), noisy rising
streets (long answers) and descending blocks (answer = number of blocks).
Case 7 is N = 3 * 10^5 with heights up to 10^6: the O(N^2) slow.cpp must
time out there. Testcases must fit the harness's 6 MiB budget, so case 8 has
N = 2 * 10^5 and case 10 has N = 10^5.
"""

import random
import sys
from pathlib import Path

MAX_N = 300_000
MAX_A = 10**6


def rising(rng: random.Random, n: int, step: int, noise: int) -> list[int]:
    return [1 + i * step + rng.randint(0, noise) for i in range(n)]


def blocks(n: int, size: int) -> list[int]:
    """Consecutive descending runs, each run above the previous one."""
    out: list[int] = []
    base = 1
    while len(out) < n:
        k = min(size, n - len(out))
        out += [base + k - 1 - j for j in range(k)]
        base += k
    return out


def main() -> None:
    out = Path(sys.argv[1])
    cases: list[tuple[list[int], int]] = []

    # --- subtask 1: N <= 500
    cases.append(([MAX_A], 500))
    rng = random.Random(20261204 + 501)
    cases.append(([rng.randint(1, MAX_A) for _ in range(500)], 500))
    rng = random.Random(20261204 + 502)
    cases.append((sorted(rng.sample(range(1, MAX_A + 1), 500), reverse=True), 500))   # decreasing: 1

    # --- subtask 2: N <= 5,000
    rng = random.Random(20261204 + 503)
    cases.append(([rng.randint(1, MAX_A) for _ in range(5000)], 5000))
    rng = random.Random(20261204 + 504)
    cases.append((sorted(rng.randint(1, 1500) for _ in range(5000)), 5000))   # non-decreasing
    rng = random.Random(20261204 + 505)
    cases.append((rising(rng, 5000, 3, 40), 5000))

    # --- subtask 3: N <= 3 * 10^5
    rng = random.Random(20261204 + 506)
    cases.append(([rng.randint(1, MAX_A) for _ in range(MAX_N)], MAX_N))      # slow.cpp must TLE here
    rng = random.Random(20261204 + 507)
    cases.append((rising(rng, 200_000, 4, 600), MAX_N))                     # up to 800,601
    rng = random.Random(20261204 + 508)
    cases.append(([rng.randint(1, 100) for _ in range(MAX_N)], MAX_N))
    cases.append((blocks(100_000, 37), MAX_N))                                # 2,703 descending blocks

    assert len(cases) == 10
    for index, (a, cap) in enumerate(cases, start=1):
        assert 1 <= len(a) <= cap <= MAX_N
        assert all(1 <= x <= MAX_A for x in a)
        lines = [str(len(a)), " ".join(map(str, a))]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
