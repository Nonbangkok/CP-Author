#!/usr/bin/env python3
"""Testcase generator for lp_idp01_rice_sacks.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N <= 6; cases 4-6 N <= 10; cases 7-10 N <= 300. Covers N = 1
(answer 0), every sack 10^9 at N = 300 (the largest answer, ~2.5 * 10^12),
light sacks between heavy ones (pouring the lightest neighbours first is
wrong), and heavy and light sacks mixed at random. Apart from N = 1 and the
all-equal case, every case is one where the "lightest adjacent pair first"
greedy and the any-two-sacks (Huffman) answer both differ from the real one.
slow.cpp tries all (N - 1)! orders: case 6 (N = 10, 362,880 orders) is its
heaviest before subtask 3, and case 7 (N = 300) must time out.
"""

import random
import sys
from pathlib import Path

MAX_N = 300
MAX_W = 10**9


def random_row(rng: random.Random, n: int, lo: int, hi: int) -> list[int]:
    return [rng.randint(lo, hi) for _ in range(n)]


def light_between_heavy(rng: random.Random, n: int) -> list[int]:
    """Runs of light sacks between heavy ones: the cheapest adjacent pair is
    always inside a light run, but light sacks should usually go together
    with a heavy neighbour only at the very end."""
    row: list[int] = []
    while len(row) < n:
        row.append(rng.randint(5 * 10**8, MAX_W))
        row.extend(rng.randint(1, 10**6) for _ in range(rng.randint(1, 6)))
    return row[:n]


def mixed_scales(rng: random.Random, n: int) -> list[int]:
    """Each sack picks a scale (units, thousands, millions or 10^9) at random."""
    return [rng.randint(1, rng.choice([10, 10**3, 10**6, MAX_W])) for _ in range(n)]


def main() -> None:
    out = Path(sys.argv[1])
    cases: list[tuple[list[int], int]] = []

    # --- subtask 1: N <= 6
    cases.append(([MAX_W], 6))                                       # one sack: 0
    rng = random.Random(20261204 + 741)
    cases.append((random_row(rng, 5, 1, 20), 6))
    rng = random.Random(20261204 + 733)
    cases.append((random_row(rng, 6, 1, MAX_W), 6))

    # --- subtask 2: N <= 10
    rng = random.Random(20261204 + 741)
    cases.append((light_between_heavy(rng, 8), 10))
    rng = random.Random(20261204 + 803)
    cases.append((mixed_scales(rng, 10), 10))
    rng = random.Random(20261204 + 760)
    cases.append((random_row(rng, 10, 1, MAX_W), 10))

    # --- subtask 3: N <= 300
    rng = random.Random(20261204 + 716)
    cases.append((random_row(rng, MAX_N, 1, MAX_W), MAX_N))             # slow.cpp must TLE here
    cases.append(([MAX_W] * MAX_N, MAX_N))                              # largest answer
    rng = random.Random(20261204 + 717)
    cases.append((light_between_heavy(rng, MAX_N), MAX_N))
    rng = random.Random(20261204 + 718)
    cases.append((mixed_scales(rng, MAX_N - 1), MAX_N))

    assert len(cases) == 10
    for index, (w, cap) in enumerate(cases, start=1):
        n = len(w)
        assert 1 <= n <= cap <= MAX_N
        assert all(1 <= x <= MAX_W for x in w)
        text = f"{n}\n{' '.join(map(str, w))}\n"
        (out / f"input{index:02d}.txt").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
