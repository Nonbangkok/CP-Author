#!/usr/bin/env python3
"""Testcase generator for lp_idp03_last_lantern.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N <= 6; cases 4-6 N <= 9; cases 7-10 N <= 300. Covers N = 1
(answer 0), every value 10^4 at N = 300 (the largest answer, 5.97 * 10^10),
a few groups of bright lanterns among dim ones, and values mixed over several
scales. Apart from N = 1 and the all-10^4 case, every case defeats three
wrong ideas (checked when the cases were made): "put out the lantern that
earns the most right now", "put out the dimmest first", and "the brightest
lantern goes out last and every other lantern gets to score against it"
(sum of adjacent products + v_max * the values not next to it). slow.cpp
tries all N! orders: case 6 (N = 9, 362,880 orders) is its heaviest before
subtask 3, and case 7 (N = 300) must time out.
"""

import random
import sys
from pathlib import Path

MAX_N = 300
MAX_V = 10**4


def random_row(rng: random.Random, n: int, lo: int, hi: int) -> list[int]:
    return [rng.randint(lo, hi) for _ in range(n)]


def bright_groups(rng: random.Random, n: int) -> list[int]:
    """Dim lanterns with a few short runs of bright ones in between."""
    row = [rng.randint(1, 100) for _ in range(n)]
    for _ in range(max(2, n // 40)):
        start = rng.randrange(n)
        for i in range(start, min(n, start + rng.randint(1, 4))):
            row[i] = rng.randint(MAX_V // 2, MAX_V)
    return row


def mixed_scales(rng: random.Random, n: int) -> list[int]:
    return [rng.randint(1, rng.choice([10, 100, 1000, MAX_V])) for _ in range(n)]


def main() -> None:
    out = Path(sys.argv[1])
    cases: list[tuple[list[int], int]] = []

    # --- subtask 1: N <= 6
    cases.append(([MAX_V], 6))                                       # one lantern: 0
    rng = random.Random(20261204 + 781)
    cases.append((random_row(rng, 5, 1, 9), 6))
    rng = random.Random(20261204 + 732)
    cases.append((random_row(rng, 6, 1, MAX_V), 6))

    # --- subtask 2: N <= 9
    rng = random.Random(20261204 + 733)
    cases.append((bright_groups(rng, 8), 9))
    rng = random.Random(20261204 + 734)
    cases.append((mixed_scales(rng, 9), 9))
    rng = random.Random(20261204 + 735)
    cases.append((random_row(rng, 9, 1, MAX_V), 9))

    # --- subtask 3: N <= 300
    rng = random.Random(20261204 + 736)
    cases.append((random_row(rng, MAX_N, 1, MAX_V), MAX_N))             # slow.cpp must TLE here
    cases.append(([MAX_V] * MAX_N, MAX_N))                              # largest answer
    rng = random.Random(20261204 + 737)
    cases.append((bright_groups(rng, MAX_N), MAX_N))
    rng = random.Random(20261204 + 738)
    cases.append((mixed_scales(rng, MAX_N - 1), MAX_N))

    assert len(cases) == 10
    for index, (v, cap) in enumerate(cases, start=1):
        n = len(v)
        assert 1 <= n <= cap <= MAX_N
        assert all(1 <= x <= MAX_V for x in v)
        text = f"{n}\n{' '.join(map(str, v))}\n"
        (out / f"input{index:02d}.txt").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
