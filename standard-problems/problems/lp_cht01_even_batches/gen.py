#!/usr/bin/env python3
"""Testcase generator for lp_cht01_even_batches (Even Batches).

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N <= 1,000; cases 4-6 N <= 5,000; cases 7-10 N = 2 * 10^5.
T is set near the weight of a batch of k parcels for a chosen k (with some
noise), and C is drawn up to about (T / 2)^2, so the best plan neither puts
everything in one batch nor takes the smallest batches allowed. L is often
larger than 1, and in cases 3, 6 and 9 L is larger than k, so the minimum
batch size really binds. Cases 3, 5 and 8 have mostly weightless parcels
(a = 0), so long runs of prefix sums are equal: many lines with the same slope.
Case 2 has the extreme values (a = 1000, T = C = 10^9), where one batch is
best. Case 10 mixes light and heavy stretches and aims at batches of about
20,000 parcels, so its numbers are large too (a 64-bit hull test overflows). Case 7 is the first full case
and must time out an O(N^2) dp.
"""

import random
import sys
from pathlib import Path

MAX_N = 200_000
MAX_A = 1000
MAX_T = 10**9
MAX_C = 10**9


def weights(rng: random.Random, n: int, kind: str) -> list[int]:
    if kind == "random":
        return [rng.randint(0, MAX_A) for _ in range(n)]
    if kind == "zeros":                        # mostly weightless parcels: equal slopes
        return [0 if rng.random() < 0.7 else rng.randint(1, MAX_A) for _ in range(n)]
    if kind == "waves":                        # light and heavy stretches
        out = []
        while len(out) < n:
            lo, hi = (0, 50) if rng.random() < 0.5 else (500, MAX_A)
            out += [rng.randint(lo, hi) for _ in range(rng.randint(1, 40))]
        return out[:n]
    raise ValueError(kind)


def make_case(rng: random.Random, n: int, L: int, kind: str, k: float):
    a = weights(rng, n, kind)
    mean = max(1.0, sum(a) / n)
    T = min(MAX_T, int(k * mean * rng.uniform(0.85, 1.15)))
    C = min(MAX_C, rng.randint(0, max(0, T * T // 4)))
    return a, T, C


def check(n: int, L: int, T: int, C: int, a: list[int]) -> None:
    assert 1 <= n <= MAX_N and 1 <= L <= n and len(a) == n
    assert 0 <= T <= MAX_T and 0 <= C <= MAX_C
    assert all(0 <= x <= MAX_A for x in a)


def main() -> None:
    out = Path(sys.argv[1])
    plans = [  # (n, L, weights, k = parcels per batch that T aims at)
        (8, 2, "random", 3),
        (300, 4, None, 0),                     # the extreme values, set below
        (1000, 9, "zeros", 4),
        (5000, 1, "random", 6),
        (5000, 3, "zeros", 10),
        (5000, 40, "waves", 12),
        (MAX_N, 3, "random", 8),
        (MAX_N, 1, "zeros", 15),
        (MAX_N, 12, "random", 9),
        (MAX_N, 6, "waves", 20_000),
    ]
    for index, (n, L, kind, k) in enumerate(plans, start=1):
        rng = random.Random(20261205 + index)
        if index == 2:
            a, T, C = [MAX_A] * n, MAX_T, MAX_C
        else:
            a, T, C = make_case(rng, n, L, kind, k)
        check(n, L, T, C, a)
        text = f"{n} {L} {T} {C}\n" + " ".join(map(str, a)) + "\n"
        (out / f"input{index:02d}.txt").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
