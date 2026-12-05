#!/usr/bin/env python3
"""Testcase generator for lp_ev02_board_race (Board Race).

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt (one line "N K D" each), deterministic,
smallest first: cases 1-3 N <= 2,000; cases 4-6 N * K <= 10^7; cases 7-10
N <= 10^6.
When K >= N the answer is exactly K (from every square i the face N - i exists,
so every roll ends the game with chance 1 / K), so every case has K < N.
Most cases have 0 < D < K - 1, so a square near the goal has both faces that
keep the token in place and faces that send it back to square 0. The two edges
are kept once each: case 3 has D = 0 (every overshoot goes back to square 0)
and case 4 has D = K - 1 (no roll ever goes back, the stay-in-place board).
Case 7 is the first full-size case: adding up every face for every square
(about 3.75 * 10^11 steps) must time out.
For each case the generator checks, mod 10^9 + 7, that the chance h[N] of one
try ending on square N (which equals 1 - b[0] in the reference) is not 0 mod p,
so the answer P / Q has Q not divisible by 10^9 + 7, as the statement promises.
"""

import sys
from pathlib import Path

MOD = 1_000_000_007
MAX_N = 1_000_000

CASES = [
    (7, 3, 1), (2000, 1999, 700), (1999, 37, 0),
    (10_000, 1000, 999), (1_000_000, 10, 4), (5000, 2000, 1234),
    (1_000_000, 500_000, 250_000), (1_000_000, 999_999, 1), (999_983, 3, 1), (777_777, 123_457, 123_455),
]


def hit_chance(n: int, k: int, d: int) -> int:
    inv = [0, 1] + [0] * (k - 1)
    for v in range(2, k + 1):
        inv[v] = (MOD - MOD // v) * inv[MOD % v] % MOD
    g = [0] * n
    window = 0
    h = 1
    for i in range(n + 1):
        if i > 0:
            h = window
        if i == n:
            break
        g[i] = h * inv[k - min(d, k - min(k, n - i))] % MOD
        window += g[i]
        if i >= k:
            window -= g[i - k]
        window %= MOD
    return h


def main() -> None:
    out = Path(sys.argv[1])
    for index, (n, k, d) in enumerate(CASES, start=1):
        assert 1 <= k < n <= MAX_N and 0 <= d <= k - 1
        if index <= 3:
            assert n <= 2000
        elif index <= 6:
            assert n * k <= 10**7
        assert hit_chance(n, k, d) != 0
        (out / f"input{index:02d}.txt").write_text(f"{n} {k} {d}\n", encoding="utf-8")


if __name__ == "__main__":
    main()
