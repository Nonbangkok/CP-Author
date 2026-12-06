#!/usr/bin/env python3
"""Testcase generator for lp_ddp01_ticket_totals.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 R <= 10^6; cases 4-6 R - L <= 10^7 (R up to 10^18); cases 7-10 the
full range. Edge cases for the tight flag: R a power of ten (cases 1, 4, 5,
7 and 9, with L = 1 in all but case 4; in cases 1 and 4 S = 1, so R itself is
a hit), a range of single-digit numbers (case 2), R = 10^18 with S = 162 so
the only hit is 10^18 - 1 = eighteen nines (case 9), and a range with no hit
at all (case 10, answer 0 0). Leading zeros add 0 to a digit sum, so shorter numbers
need no special case here (cases 1, 3, 5, 7 and 8 mix lengths). Case 7
(L = 1, R = 10^18, S = 81, the largest count) is where slow.cpp, which walks
every x, must time out; cases 4-6 (10^7 numbers each) are its heaviest
before that.
"""

import random
import sys
from pathlib import Path

MAX_R = 10**18
MAX_S = 162


def digit_sum(x: int) -> int:
    return sum(map(int, str(x)))


def main() -> None:
    out = Path(sys.argv[1])
    cases: list[tuple[int, int, int, int]] = []          # (L, R, S, subtask)

    # --- subtask 1: R <= 10^6
    cases.append((1, 10**6, 1, 1))                       # 1, 10, ..., 10^6: R itself counts
    cases.append((4, 9, 7, 1))                           # single digits: only 7
    rng = random.Random(20261205 + 211)
    lo = rng.randint(10, 999)
    hi = rng.randint(900_000, 10**6 - 1)
    cases.append((lo, hi, 27, 1))

    # --- subtask 2: R - L <= 10^7
    cases.append((MAX_R - 10**7, MAX_R, 1, 2))           # only 10^18 itself
    cases.append((1, 10**7, 10, 2))                      # L = 1, R a power of ten
    rng = random.Random(20261205 + 212)
    lo = rng.randint(4 * 10**17, 6 * 10**17)
    hi = lo + 10**7
    cases.append((lo, hi, digit_sum(lo // 10**8) + 33, 2))  # the low 8 digits decide

    # --- subtask 3: full
    cases.append((1, MAX_R, 81, 3))                      # slow.cpp must time out here
    rng = random.Random(20261205 + 213)
    cases.append((rng.randint(1, 10**9), rng.randint(6 * 10**17, 8 * 10**17), 60, 3))
    cases.append((1, MAX_R, MAX_S, 3))                   # only eighteen nines
    cases.append((2 * 10**17, 9 * 10**17, 1, 3))         # no hit: 0 0

    assert len(cases) == 10
    for index, (lo, hi, s, sub) in enumerate(cases, start=1):
        assert 1 <= lo <= hi <= MAX_R and 1 <= s <= MAX_S
        if sub == 1:
            assert hi <= 10**6
        if sub == 2:
            assert hi - lo <= 10**7
        (out / f"input{index:02d}.txt").write_text(f"{lo} {hi} {s}\n", encoding="utf-8")


if __name__ == "__main__":
    main()
