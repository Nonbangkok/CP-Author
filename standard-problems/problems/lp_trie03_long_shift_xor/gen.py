#!/usr/bin/env python3
"""Testcase generator for lp_trie03_long_shift_xor (Long Shift XOR).

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N <= 500; cases 4-6 N <= 5,000; cases 7-10 N <= 2 * 10^5.
Codes are either XORs of a few random 30-bit vectors (a small span, so the
answer is not simply 2^30 - 1) or built from prefix XORs where only a few
positions carry bit 29 (rare_top), so the length rule decides the answer.
In cases 2, 3, 4, 5 and 9 allowing every length gives a larger answer; in
cases 2 and 4 so does L - 1 (an off-by-one in the lazy insertion), and L + 1
gives a smaller one. Also covers N = 1, L = N (only the whole array), L = 1
(no length rule), all codes equal (odd shifts give the code, even shifts 0),
and small codes below 2^10 with only 66 allowed shifts. Case 7 (the largest)
has N = 200,000 and L = 1,000, the worst case for the trie (about 2 * 10^5
inserts and queries) and about 2 * 10^10 steps for the O(N^2) slow.cpp, which
must time out there. Testcases must fit the harness's 6 MiB budget, so only
case 7 is full size.
"""

import random
import sys
from pathlib import Path

MAX_N = 200_000
TOP = 1 << 30


def span_codes(rng: random.Random, n: int, k: int) -> list[int]:
    basis = [rng.randrange(1, TOP) for _ in range(k)]
    out = []
    for _ in range(n):
        x = 0
        for b in basis:
            if rng.random() < 0.5:
                x ^= b
        out.append(x)
    return out


def rare_top(rng: random.Random, n: int, tops: list[int]) -> list[int]:
    """Built from the prefix XORs: pre[i] is a random value below 2^29, except
    at the positions in tops, which also get bit 29. Only a pair (top, other)
    can reach bit 29, so the best key hangs on which partners are far enough
    away: with tops in the middle and L close to N / 2, only a handful of
    partners near both ends are allowed."""
    pre = [0] + [rng.randrange(TOP // 2) for _ in range(n)]
    for t in tops:
        pre[t] |= TOP // 2
    return [pre[i] ^ pre[i - 1] for i in range(1, n + 1)]


def validate(n: int, L: int, a: list[int], cap: int) -> None:
    assert 1 <= L <= n <= cap <= MAX_N and len(a) == n
    assert all(0 <= x < TOP for x in a)


def main() -> None:
    out = Path(sys.argv[1])
    cases: list[tuple[int, list[int], int]] = []

    # --- subtask 1: N <= 500
    cases.append((1, [123456789], 500))                                       # N = 1
    rng = random.Random(20261205 + 404)
    cases.append((149, rare_top(rng, 300, [150]), 500))                       # L - 1 and L + 1 both change it
    rng = random.Random(20261205 + 302)
    cases.append((500, span_codes(rng, 500, 12), 500))                        # L = N: XOR of all

    # --- subtask 2: N <= 5,000
    rng = random.Random(20261205 + 504)
    cases.append((2494, rare_top(rng, 5000, [2500, 2503]), 5000))             # L - 1 and L + 1 both change it
    rng = random.Random(20261205 + 500)
    cases.append((4990, [rng.randrange(1 << 10) for _ in range(5000)], 5000)) # small codes, 66 shifts
    rng = random.Random(20261205 + 306)
    cases.append((1, span_codes(rng, 5000, 8), 5000))                         # L = 1

    # --- subtask 3: N <= 2 * 10^5
    rng = random.Random(20261205 + 307)
    cases.append((1000, span_codes(rng, MAX_N, 16), MAX_N))                   # slow.cpp must TLE here
    cases.append((2, [987654321] * 50_000, MAX_N))                            # all equal: answer the code
    rng = random.Random(20261205 + 600)
    cases.append((30_000, rare_top(rng, 50_000, [45_000, 45_002, 45_003, 45_007, 45_010]), MAX_N))
    rng = random.Random(20261205 + 310)
    cases.append((3, span_codes(rng, 50_000, 20), MAX_N))

    assert len(cases) == 10
    for index, (L, a, cap) in enumerate(cases, start=1):
        validate(len(a), L, a, cap)
        lines = [f"{len(a)} {L}", " ".join(map(str, a))]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
