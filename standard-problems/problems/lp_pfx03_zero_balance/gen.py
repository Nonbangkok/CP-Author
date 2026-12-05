#!/usr/bin/env python3
"""Testcase generator for lp_pfx03_zero_balance.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N <= 500; cases 4-6 N <= 5,000; cases 7-10 N = 200,000. The minimum
length L covers L = 1 (cases 1, 2, 7), L = N (cases 1, 4) and values in
between. Every subarray is tried by the O(N^2) slow.cpp, about 2e10 sums at
N = 200,000 with L = 1, so it must time out on case 7. Case 8 is all zeros with
S = 0 and L = 1,000: every block of at least L entries counts,
(N - L + 1)(N - L + 2)/2 = 19,800,798,501 of them, beyond int. Case 5 drifts the
prefix sums up to about 2e12, and case 9 walks them to a few 1e11 with long
blocks (L = 50,000) that still sum to exactly 10^9. Where S comes from "sub",
it is the sum of a random block of at least L entries, so the answer is at
least 1. The hash map is not attacked.
"""

import random
import sys
from pathlib import Path

LIMIT = 10**9


def values(rng: random.Random, n: int, kind) -> list[int]:
    if kind == "zero":
        return [0] * n
    if kind == "big":
        return [rng.randint(-LIMIT, LIMIT) for _ in range(n)]
    if kind == "steps":  # +-10^9 and 0: equal prefix sums are common, and they drift far
        return [rng.choices([LIMIT, -LIMIT, 0], weights=[6, 2, 2])[0] for _ in range(n)]
    if kind == "walk":  # +-10^9 and 0 with no drift: long blocks still sum to +-10^9 often
        return [rng.choices([LIMIT, -LIMIT, 0], weights=[4, 4, 2])[0] for _ in range(n)]
    return [rng.randint(-kind, kind) for _ in range(n)]


def pick_sum(rng: random.Random, a: list[int], length: int) -> int:
    """The sum of a random block of at least `length` entries, within |S| <= 10^9."""
    n = len(a)
    for _ in range(1000):
        size = rng.randint(length, min(n, length + 3))
        l = rng.randint(0, n - size)
        s = sum(a[l:l + size])
        if abs(s) <= LIMIT:
            return s
    raise SystemExit("no block sum within the bound; change the plan")


def case(rng: random.Random, n: int, length: int, kind, s) -> str:
    a = values(rng, n, kind)
    if s == "sub":
        s = pick_sum(rng, a, length)
    return f"{n} {length} {s}\n{' '.join(map(str, a))}\n"


def main() -> None:
    out = Path(sys.argv[1])
    plans = [
        (1, 1, "big", "sub"),             # L = 1 = N
        (500, 1, 3, 2),
        (500, 250, "zero", 0),
        (5000, 5000, 3, "sub"),           # L = N: only the whole book can count
        (5000, 3, "steps", LIMIT),
        (5000, 37, 5, -3),
        (200000, 1, 3, 1),                # first large case: slow.cpp must TLE here
        (200000, 1000, "zero", 0),        # the largest answer
        (200000, 50000, "walk", LIMIT),
        (200000, 7, "big", "sub"),
    ]
    for index, (n, length, kind, s) in enumerate(plans, start=1):
        rng = random.Random(20261204 + 200 + index)
        (out / f"input{index:02d}.txt").write_text(case(rng, n, length, kind, s), encoding="utf-8")


if __name__ == "__main__":
    main()
