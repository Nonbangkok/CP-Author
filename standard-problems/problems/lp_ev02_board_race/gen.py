#!/usr/bin/env python3
"""Testcase generator for lp_ev02_board_race (Board Race).

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt (one line "N K" each), deterministic, smallest
first: cases 1-3 N <= 2,000; cases 4-6 N * K <= 10^7; cases 7-10 N <= 10^6.
When K >= N the answer is exactly K (every square up to N can be reached from
square 0 in one roll), so every case has K < N, and most have K far from both
1 and N. Case 5 is a long board with a small die (N = 10^6, K = 10), case 9 the
smallest die that can overshoot (K = 2). Case 7 is the first full-size case:
adding up every face for every square (about 3.75 * 10^11 steps) must time out.
For each case the generator checks, mod 10^9 + 7, that the chance h[N] of one
try ending on square N is not 0 mod p, so the answer P / Q has Q not divisible
by 10^9 + 7, as the statement promises.
"""

import sys
from pathlib import Path

MOD = 1_000_000_007
MAX_N = 1_000_000

CASES = [
    (7, 3), (2000, 1999), (1999, 37),
    (10_000, 1000), (1_000_000, 10), (5000, 2000),
    (1_000_000, 500_000), (1_000_000, 999_999), (999_983, 2), (777_777, 123_457),
]


def hit_chance(n: int, k: int) -> int:
    inv_k = pow(k, MOD - 2, MOD)
    h = [0] * (n + 1)
    h[0] = 1
    window = 1
    for i in range(1, n + 1):
        h[i] = window * inv_k % MOD
        window += h[i]
        if i >= k:
            window -= h[i - k]
        window %= MOD
    return h[n]


def main() -> None:
    out = Path(sys.argv[1])
    for index, (n, k) in enumerate(CASES, start=1):
        assert 1 <= k < n <= MAX_N
        if index <= 3:
            assert n <= 2000
        elif index <= 6:
            assert n * k <= 10**7
        assert hit_chance(n, k) != 0
        (out / f"input{index:02d}.txt").write_text(f"{n} {k}\n", encoding="utf-8")


if __name__ == "__main__":
    main()
