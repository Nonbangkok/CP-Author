#!/usr/bin/env python3
"""Testcase generator for lp_pfx03_zero_balance.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N <= 500; cases 4-6 N <= 5,000; cases 7-10 N = 200,000. Every
subarray is tried by the O(N^2) slow.cpp, about 2e10 sums at N = 200,000, so
it must time out on case 7. Case 8 is all zeros with S = 0: every one of the
N(N+1)/2 = 20,000,100,000 subarrays counts, beyond int. Case 9 drifts the
prefix sums up to about 8e13. Where S comes from "sub", it is the sum of a
random subarray, so the answer is at least 1. The hash map is not attacked.
"""

import random
import sys
from pathlib import Path

LIMIT = 10**9


def values(rng: random.Random, n: int, kind: str) -> list[int]:
    if kind == "zero":
        return [0] * n
    if kind == "big":
        return [rng.randint(-LIMIT, LIMIT) for _ in range(n)]
    if kind == "steps":  # +-10^9 and 0: equal prefix sums are common, and they drift far
        return [rng.choices([LIMIT, -LIMIT, 0], weights=[6, 2, 2])[0] for _ in range(n)]
    return [rng.randint(-kind, kind) for _ in range(n)]


def case(rng: random.Random, n: int, kind, s) -> str:
    a = values(rng, n, kind)
    if s == "sub":
        l = rng.randint(0, n - 1)
        r = rng.randint(l, n - 1)
        s = sum(a[l:r + 1])
        if abs(s) > LIMIT:  # keep |S| within the statement's bound
            s = a[l]
    return f"{n} {s}\n{' '.join(map(str, a))}\n"


def main() -> None:
    out = Path(sys.argv[1])
    plans = [
        (1, "big", "sub"),
        (500, 3, 2),
        (500, "zero", 0),
        (5000, "big", "sub"),
        (5000, "steps", LIMIT),
        (5000, 5, -3),
        (200000, 3, 1),               # first large case: slow.cpp must TLE here
        (200000, "zero", 0),          # the largest answer
        (200000, "steps", LIMIT),
        (200000, "big", "sub"),
    ]
    for index, (n, kind, s) in enumerate(plans, start=1):
        rng = random.Random(20261204 + 200 + index)
        (out / f"input{index:02d}.txt").write_text(case(rng, n, kind, s), encoding="utf-8")


if __name__ == "__main__":
    main()
