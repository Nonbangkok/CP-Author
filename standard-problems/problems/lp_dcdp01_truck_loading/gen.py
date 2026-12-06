#!/usr/bin/env python3
"""Testcase generator for lp_dcdp01_truck_loading (Truck Loading).

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N <= 200; cases 4-6 N <= 2,000; cases 7-10 N = 10^5.
The capacity U is set from the smallest capacity that K trucks can manage
(the classic min-max split, found by binary search on a greedy count):
"tight" U is exactly that value (it changes the answer in cases 4 and 8,
not in case 1, where the best split already fits); "near" U is a
few percent above it, so it binds on some trucks only; "loose" U is the
total weight, so it never binds. Case 2 has one parcel heavier than U
(the others fit in K trucks) and case 6 sets U one below the tight value,
so both print -1. Case 10 has every parcel at the maximum weight and
K = 2, so the answer is near the largest possible (about 5 * 10^13).
Case 7 is the first full case and must time out an O(K * N^2) dp.
"""

import random
import sys
from pathlib import Path

MAX_N = 100_000
MAX_K = 20
MAX_A = 10_000
MAX_U = 10**9


def weights(rng: random.Random, n: int, kind: str) -> list[int]:
    if kind == "random":
        return [rng.randint(1, MAX_A) for _ in range(n)]
    if kind == "small":
        return [rng.randint(1, 20) for _ in range(n)]
    if kind == "waves":                        # light and heavy stretches
        out: list[int] = []
        while len(out) < n:
            lo, hi = (1, 300) if rng.random() < 0.5 else (6_000, MAX_A)
            out += [rng.randint(lo, hi) for _ in range(rng.randint(1, 500))]
        return out[:n]
    if kind == "max":
        return [MAX_A] * n
    raise ValueError(kind)


def trucks_needed(a: list[int], U: int) -> int:
    count, load = 1, 0
    for x in a:
        if x > U:
            return 10**9
        if load + x > U:
            count, load = count + 1, x
        else:
            load += x
    return count


def tight_capacity(a: list[int], K: int) -> int:
    lo, hi = max(a), sum(a)
    while lo < hi:
        mid = (lo + hi) // 2
        if trucks_needed(a, mid) <= K:
            hi = mid
        else:
            lo = mid + 1
    return lo


def capacity(rng: random.Random, a: list[int], K: int, mode: str) -> int:
    t = tight_capacity(a, K)
    if mode == "tight":
        return t
    if mode == "short":                        # one below: K trucks cannot do it
        return t - 1
    if mode == "near":
        return int(t * rng.uniform(1.03, 1.10))
    if mode == "loose":
        return sum(a)
    if mode == "huge":
        return MAX_U
    raise ValueError(mode)


def check(n: int, K: int, U: int, a: list[int]) -> None:
    assert 1 <= n <= MAX_N and 1 <= K <= min(n, MAX_K) and len(a) == n
    assert 1 <= U <= MAX_U and all(1 <= x <= MAX_A for x in a)


def main() -> None:
    out = Path(sys.argv[1])
    plans = [  # (n, K, weights, capacity mode)
        (10, 3, "small", "tight"),
        (120, 20, "small", None),              # one parcel over U, set below
        (200, 20, "random", "loose"),
        (2000, 20, "random", "tight"),
        (2000, 7, "waves", "near"),
        (2000, 12, "waves", "short"),
        (MAX_N, 20, "random", "loose"),
        (MAX_N, 20, "random", "tight"),
        (MAX_N, 13, "waves", "near"),
        (MAX_N, 2, "max", "huge"),
    ]
    for index, (n, K, kind, mode) in enumerate(plans, start=1):
        rng = random.Random(20261205 + 70 * index)
        a = weights(rng, n, kind)
        if mode is None:                       # fits by count, one parcel too heavy
            U = capacity(rng, a, K, "tight")
            a[rng.randrange(n)] = U + 1
        else:
            U = capacity(rng, a, K, mode)
        check(n, K, U, a)
        text = f"{n} {K} {U}\n" + " ".join(map(str, a)) + "\n"
        (out / f"input{index:02d}.txt").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
