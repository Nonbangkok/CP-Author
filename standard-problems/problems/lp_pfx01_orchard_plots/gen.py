#!/usr/bin/env python3
"""Testcase generator for lp_pfx01_orchard_plots.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N, M <= 50, Q <= 1,000; cases 4-6 N, M <= 200, Q <= 5,000;
cases 7-10 N = M = 300. Case 7 asks 30,000 blocks that each cover most of the
orchard, so re-adding every block plot by plot (about 2e9 additions) must time
out there (case 10 does the same with 10,000 blocks and values up to 10^9).
Case 8 is all 10^9: its whole-orchard sum 9e13 is far beyond int.
Values stay small where they can, to keep the cases inside the size budget.
"""

import random
import sys
from pathlib import Path

LIMIT = 10**9


def grid(rng: random.Random, n: int, m: int, values: str) -> list[list[int]]:
    if values == "max":
        return [[LIMIT] * m for _ in range(n)]
    span = {"big": LIMIT, "mid": 99, "small": 9}[values]
    return [[rng.randint(-span, span) for _ in range(m)] for _ in range(n)]


def span_pair(rng: random.Random, size: int, kind: str) -> tuple[int, int]:
    if kind == "wide":
        return rng.randint(1, max(1, size // 10)), rng.randint(size - size // 10, size)
    if kind == "short":
        lo = rng.randint(1, size)
        return lo, min(size, lo + rng.randint(0, 3))
    if kind == "point":
        lo = rng.randint(1, size)
        return lo, lo
    return tuple(sorted((rng.randint(1, size), rng.randint(1, size))))


def case(rng: random.Random, n: int, m: int, q: int, values: str, blocks: str) -> str:
    lines = [f"{n} {m} {q}"]
    lines += [" ".join(map(str, row)) for row in grid(rng, n, m, values)]
    for index in range(q):
        if index == 0:
            r1, r2, c1, c2 = 1, n, 1, m  # the whole orchard first: the largest sum
        else:
            kind = blocks if blocks != "mixed" else rng.choice(["wide", "short", "point", "any"])
            r1, r2 = span_pair(rng, n, kind)
            c1, c2 = span_pair(rng, m, kind)
        lines.append(f"{r1} {c1} {r2} {c2}")
    return "\n".join(lines) + "\n"


def main() -> None:
    out = Path(sys.argv[1])
    plans = [
        (1, 1, 1, "big", "any"),
        (1, 50, 1000, "big", "mixed"),           # a single row
        (50, 50, 1000, "big", "mixed"),
        (200, 200, 5000, "big", "mixed"),
        (200, 1, 5000, "mid", "mixed"),          # a single column
        (200, 200, 5000, "small", "any"),
        (300, 300, 30000, "small", "wide"),      # first large case: slow.cpp must TLE here
        (300, 300, 1000, "max", "mixed"),        # every plot 10^9
        (300, 300, 100000, "small", "mixed"),    # the most queries
        (300, 300, 10000, "big", "wide"),
    ]
    for index, (n, m, q, values, blocks) in enumerate(plans, start=1):
        rng = random.Random(20261204 + index)
        (out / f"input{index:02d}.txt").write_text(case(rng, n, m, q, values, blocks), encoding="utf-8")


if __name__ == "__main__":
    main()
