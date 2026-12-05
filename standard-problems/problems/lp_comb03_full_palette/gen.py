#!/usr/bin/env python3
"""Testcase generator for lp_comb03_full_palette.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (no randomness, one fence per
case), smallest first: cases 1-3 N, K <= 10; cases 4-6 N, K <= 2,000; cases
7-10 N up to 10^9 and K up to 5 * 10^5. Each subtask has a case with K > N
(answer 0), a case with W = 0 (only team colours, so the last
inclusion-exclusion term is 0^N) and one with K = N or K = 1; case 3 is the
minimum N = 1. slow.cpp paints
board by board in O(N * K): case 4 (N = 2,000, K = 1,999) is its worst case
inside subtask 2, and case 7 (N = 10^9, K = 5 * 10^5, W = 10^6) must time out.
Every full-size case has K near 5 * 10^5, so the sum runs over that many terms.
"""

import sys
from pathlib import Path

CASES = [
    (10, 10, 0),             # K = N: every board a different team colour, 10!
    (9, 4, 6),
    (1, 2, 3),               # N = 1 and K > N: 0
    (2000, 1999, 10**6),     # slow.cpp's worst case in subtask 2
    (1999, 2000, 3),         # K = N + 1: 0
    (2000, 1, 0),            # K = 1 and W = 0: every board the one team colour, 1
    (10**9, 500000, 10**6),  # slow.cpp must time out here
    (999999937, 499979, 0),  # W = 0: plain "every colour used"
    (499999, 500000, 10**6), # K = N + 1 at full size: 0
    (500000, 500000, 999999),  # K = N at full size: 500000!
]


def main() -> None:
    out = Path(sys.argv[1])
    for index, (n, k, w) in enumerate(CASES, start=1):
        (out / f"input{index:02d}.txt").write_text(f"{n} {k} {w}\n", encoding="utf-8")


if __name__ == "__main__":
    main()
