#!/usr/bin/env python3
"""Testcase generator for lp_dpp02_stepping_stones.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N <= 1,000; cases 4-6 N, K <= 10^4; cases 7-10 N, K <= 10^6.
Covers N = K = 1, K > N (every good stone is optional: 2^(good stones) mod
p), stone N cracked (answer 0), a run of K cracked stones (cannot be crossed:
answer 0), runs of K - 1 (just crossable), no cracked stone at all with
N = K = 10^4 (slow.cpp's worst case inside subtask 2), K = 2
(Fibonacci-like), and counts far past 10^9 + 7 everywhere else.
Case 7 has N = 10^6, K = 10^5: the O(N * K) slow.cpp must time out there.
Each max case is about 1 MB, inside the harness's 6 MiB budget.
"""

import random
import sys
from pathlib import Path

MAX_N = 10**6
MAX_K = 10**6


def stones(rng: random.Random, n: int, crack: float) -> list[str]:
    s = ["#" if rng.random() < crack else "." for _ in range(n + 1)]
    s[0] = "."
    s[n] = "."
    return s


def no_run(rng: random.Random, n: int, crack: float, k: int) -> list[str]:
    """Random cracks, but never k cracked stones in a row (always crossable)."""
    s = stones(rng, n, crack)
    run = 0
    for i in range(n + 1):
        run = run + 1 if s[i] == "#" else 0
        if run == k:
            s[i] = "."
            run = 0
    return s


def main() -> None:
    out = Path(sys.argv[1])
    cases: list[tuple[int, int, list[str], int, int]] = []

    # --- subtask 1: N <= 1,000
    cases.append((1, 1, [".", "."], 1000, MAX_K))                                # 1
    rng = random.Random(20261204 + 521)
    cases.append((1000, MAX_K, stones(rng, 1000, 0.3), 1000, MAX_K))              # K > N
    rng = random.Random(20261204 + 522)
    s = stones(rng, 999, 0.2)
    s[999] = "#"
    cases.append((999, 4, s, 1000, MAX_K))                                       # stone N cracked: 0

    # --- subtask 2: N, K <= 10^4
    cases.append((10000, 10000, ["."] * 10001, 10000, 10000))                    # no cracks, slow's worst
    rng = random.Random(20261204 + 523)
    s = no_run(rng, 10000, 0.3, 50)
    for i in range(3000, 3049):
        s[i] = "#"                                                               # 49 cracked: just crossable
    s[2999] = s[3049] = "."
    cases.append((10000, 50, s, 10000, 10000))
    rng = random.Random(20261204 + 524)
    s = no_run(rng, 10000, 0.25, 7)
    for i in range(6000, 6007):
        s[i] = "#"                                                               # 7 cracked: blocked, 0
    cases.append((10000, 7, s, 10000, 10000))

    # --- subtask 3: N, K <= 10^6
    rng = random.Random(20261204 + 525)
    cases.append((MAX_N, 100_000, stones(rng, MAX_N, 0.1), MAX_N, MAX_K))        # slow.cpp must TLE here
    rng = random.Random(20261204 + 526)
    cases.append((MAX_N, MAX_K, stones(rng, MAX_N, 0.001), MAX_N, MAX_K))
    rng = random.Random(20261204 + 527)
    cases.append((MAX_N, 2, no_run(rng, MAX_N, 0.3, 2), MAX_N, MAX_K))
    rng = random.Random(20261204 + 528)
    s = no_run(rng, MAX_N, 0.4, 1000)
    for start in range(1000, MAX_N - 2000, 250_000):
        for i in range(start, start + 999):
            s[i] = "#"                                                           # runs of K - 1 cracked
        s[start - 1] = s[start + 999] = "."
    cases.append((MAX_N, 1000, s, MAX_N, MAX_K))

    assert len(cases) == 10
    for index, (n, k, s, cap_n, cap_k) in enumerate(cases, start=1):
        assert 1 <= n <= cap_n <= MAX_N and 1 <= k <= cap_k <= MAX_K
        assert len(s) == n + 1 and s[0] == "." and set(s) <= {".", "#"}
        lines = [f"{n} {k}", "".join(s)]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
