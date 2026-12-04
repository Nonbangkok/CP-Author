#!/usr/bin/env python3
"""Testcase generator for lp_comb01_team_picks.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 n <= 1,000 and Q <= 10^4; cases 4-6 n <= 10^5 and Q <= 1,000; cases
7-10 n <= 10^6. Every case except 4 has queries with r > n (answer 0), r = n
(answer 1) and r = 1 (case 4 repeats slow.cpp's worst query). slow.cpp
multiplies min(r, n - r) terms per query: case 4 (1,000 queries of
C(10^5, 5 * 10^4)) is its worst case inside subtask 2, and case 7
(2 * 10^5 queries, the first C(10^6, 5 * 10^5)) must time out. Case 7 is the
only case at Q = 2 * 10^5 (the harness's 6 MiB testcase budget); cases 8-10 keep
n up to 10^6 with fewer queries.
"""

import random
import sys
from pathlib import Path

MAX_N = 10**6


def ask(rng: random.Random, lo: int, hi: int, kind: str) -> tuple[int, int]:
    n = rng.randint(lo, hi)
    if kind == "mixed":
        kind = rng.choices(["any", "over", "edge", "half"], weights=(5, 2, 2, 1))[0]
    if kind == "over":  # not enough athletes: answer 0
        n = min(n, MAX_N - 1)
        return n, rng.randint(n + 1, min(MAX_N, n + max(1, n // 4)))
    if kind == "edge":
        return n, rng.choice([1, n, max(1, n - 1), min(MAX_N, n + 1)])
    if kind == "half":
        return n, max(1, n // 2 + rng.randint(-2, 2))
    return n, rng.randint(1, n)


def case(rng: random.Random, q: int, lo: int, hi: int, kind: str,
         first: list[tuple[int, int]]) -> str:
    asks = list(first)
    while len(asks) < q:
        n, r = ask(rng, lo, hi, kind)
        if r > n and n == MAX_N:  # keep r <= 10^6
            r = n
        asks.append((n, r))
    return f"{q}\n" + "".join(f"{n} {r}\n" for n, r in asks[:q])


def main() -> None:
    out = Path(sys.argv[1])
    small = [(1, 1), (1, 2), (2, 1), (5, 2), (4, 4), (3, 5), (20, 10), (1000, 500),
             (1000, 1000), (1000, 1001), (1, 1000)]
    mid = [(10**5, 5 * 10**4), (10**5, 10**5), (10**5, 10**5 + 1), (1, 10**5), (99999, 1)]
    big = [(MAX_N, MAX_N // 2), (MAX_N, MAX_N), (1, MAX_N), (MAX_N - 1, MAX_N),
           (MAX_N, 1), (999983, 499991)]
    plans = [
        (60, 1, 20, "mixed", small[:7]),
        (5000, 1, 1000, "mixed", small),
        (10000, 900, 1000, "half", [(1000, 500)] * 10 + small),
        (1000, 10**5, 10**5, "half", [(10**5, 5 * 10**4)] * 1000),   # slow.cpp's worst in subtask 2
        (1000, 1, 10**5, "mixed", mid),
        (1000, 9 * 10**4, 10**5, "mixed", mid[::-1]),
        (200000, MAX_N // 2, MAX_N, "mixed", big),                     # slow.cpp must time out here
        (12000, 1, MAX_N, "mixed", big[::-1]),
        (12000, 1, MAX_N, "edge", [(MAX_N - 1, MAX_N), (7, 8)]),
        (12000, MAX_N - 1000, MAX_N, "mixed", [(MAX_N, MAX_N // 2), (MAX_N, 3)]),
    ]
    for index, (q, lo, hi, kind, first) in enumerate(plans, start=1):
        rng = random.Random(20261210 + index)
        (out / f"input{index:02d}.txt").write_text(case(rng, q, lo, hi, kind, first), encoding="utf-8")


if __name__ == "__main__":
    main()
