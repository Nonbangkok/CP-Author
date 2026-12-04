#!/usr/bin/env python3
"""Testcase generator for lp_comb02_candy_shares.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N, K <= 50 and Q <= 1,000; cases 4-6 N, K <= 2,000 and Q <= 5; cases
7-10 N, K, L <= 10^6. Every case except 4 (slow.cpp's worst query repeated)
mixes the kinds below: shares that fit (K * L < N), exact fits (K * L = N,
answer 1), impossible shares (K * L > N, answer 0, including K * L far past
2^31 so a 32-bit product wraps), L = 0 and K = 1. slow.cpp runs an O(K * N)
DP per query: case 4 (five queries N = K = 2,000, L = 0) is its worst case
inside subtask 2, and case 7 must time out. Case 7 is the only case at
Q = 10^5 (the harness's 6 MiB testcase budget).
"""

import random
import sys
from pathlib import Path

TOP = 10**6


def share(rng: random.Random, max_nk: int, kind: str) -> tuple[int, int, int]:
    if kind == "mixed":
        kind = rng.choices(["fit", "over", "exact", "zero", "one", "huge"],
                           weights=(10, 4, 2, 2, 1, 1))[0]
    n = rng.randint(1, max_nk)
    k = rng.randint(1, max_nk)
    if kind == "fit":  # K * L <= N, the answer is a real binomial
        k = rng.randint(1, n)
        return n, k, rng.randint(0, n // k)
    if kind == "over":  # not enough candies for everyone's L: answer 0
        k = rng.randint(1, max_nk)
        return n, k, rng.randint(n // k + 1, min(TOP, n // k + 1 + rng.randint(0, 3)))
    if kind == "exact":  # every candy is needed for the minimums: answer 1
        divisors = [d for d in range(1, min(n, 2000) + 1) if n % d == 0]
        k = rng.choice(divisors)
        return n, k, n // k
    if kind == "zero":
        return n, k, 0
    if kind == "one":
        return n, 1, rng.randint(0, n + 1) if n < TOP else rng.randint(0, n)
    # "huge": K * L passes 2^31 (int would wrap), always more than N
    k = rng.randint(max(1, max_nk // 2), max_nk)
    return n, k, rng.randint(max(1, TOP // 2), TOP)


def case(rng: random.Random, q: int, max_nk: int, kind: str,
         first: list[tuple[int, int, int]]) -> str:
    shares = list(first)
    while len(shares) < q:
        shares.append(share(rng, max_nk, kind))
    return f"{q}\n" + "".join(f"{n} {k} {l}\n" for n, k, l in shares[:q])


def main() -> None:
    out = Path(sys.argv[1])
    small = [(5, 3, 1), (5, 3, 0), (5, 3, 2), (6, 3, 2), (1, 1, 0), (1, 1, 1), (1, 1, 2),
             (50, 50, 0), (50, 50, 1), (50, 1, 50), (1, 50, 10**6), (50, 7, 8)]
    mid = [(2000, 2000, 0), (2000, 1000, 2), (2000, 7, 300), (2000, 1, 2000), (1999, 2000, 1)]
    big = [(TOP, TOP, 0), (TOP, TOP, TOP), (TOP, TOP, 1), (TOP, 1000, 1000),
           (TOP, 1000, 1001), (TOP, 1, 0), (TOP, 46341, 46341), (999983, 2, 499992),
           (TOP, 500000, 2), (1, TOP, 0)]
    plans = [
        (12, 50, "mixed", small),
        (1000, 50, "mixed", small),
        (1000, 50, "mixed", small[::-1]),
        (5, 2000, "mixed", [(2000, 2000, 0)] * 5),             # slow.cpp's worst in subtask 2
        (5, 2000, "mixed", mid),
        (5, 2000, "mixed", [(2000, 2000, 1), (1500, 1999, 0), (2000, 3, 1000), (1, 2000, 0), (2000, 64, 31)]),
        (100000, TOP, "mixed", big),                           # slow.cpp must time out here
        (15000, TOP, "mixed", big[::-1]),
        (15000, TOP, "mixed", [(TOP, 2000, 500), (TOP, 1000, 1000), (TOP, 999, 1002)]),
        (15000, TOP, "mixed", [(TOP, TOP // 2, 2), (TOP, TOP, 0), (TOP, 2, TOP)]),
    ]
    for index, (q, max_nk, kind, first) in enumerate(plans, start=1):
        rng = random.Random(20261220 + index)
        (out / f"input{index:02d}.txt").write_text(case(rng, q, max_nk, kind, first), encoding="utf-8")


if __name__ == "__main__":
    main()
