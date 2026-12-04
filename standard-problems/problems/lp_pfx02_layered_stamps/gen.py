#!/usr/bin/env python3
"""Testcase generator for lp_pfx02_layered_stamps.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N, M, K <= 100; cases 4-6 N, M <= 300, K <= 3,000; cases 7-10
N = M = 1,000. Case 7 has 30,000 stamps, a third of them covering most of the
sheet, so painting cell by cell (about 8e9 steps) must time out there; case 10 has
50,000 stamps that all share the centre cell. T is picked from the real layer
counts (the most common one, the largest, 0, or K), so the answers are not
all zero.
"""

import random
import sys
from collections import Counter
from itertools import accumulate
from operator import add
from pathlib import Path


def span_pair(rng: random.Random, size: int, kind: str) -> tuple[int, int]:
    if kind == "wide":
        return rng.randint(1, max(1, size // 10)), rng.randint(size - size // 10, size)
    if kind == "short":
        lo = rng.randint(1, size)
        return lo, min(size, lo + rng.randint(0, 5))
    if kind == "centre":  # always contains the middle cell
        mid = (size + 1) // 2
        return rng.randint(1, mid), rng.randint(mid, size)
    return tuple(sorted((rng.randint(1, size), rng.randint(1, size))))


def layer_counts(n: int, m: int, stamps: list[tuple[int, int, int, int]]) -> Counter:
    d = [[0] * (m + 2) for _ in range(n + 2)]
    for r1, c1, r2, c2 in stamps:
        d[r1][c1] += 1
        d[r1][c2 + 1] -= 1
        d[r2 + 1][c1] -= 1
        d[r2 + 1][c2 + 1] += 1
    counts: Counter = Counter()
    above = [0] * (m + 2)
    for i in range(1, n + 1):
        above = list(map(add, above, accumulate(d[i])))
        counts.update(above[1:m + 1])
    return counts


def case(rng: random.Random, n: int, m: int, k: int, kind: str, pick: str) -> str:
    stamps = []
    for _ in range(k):
        this = kind if kind != "mixed" else rng.choice(["wide", "short", "any"])
        r1, r2 = span_pair(rng, n, this)
        c1, c2 = span_pair(rng, m, this)
        stamps.append((r1, c1, r2, c2))
    counts = layer_counts(n, m, stamps)
    if pick == "zero":
        t = 0
    elif pick == "all":
        t = k
    elif pick == "max":
        t = max(counts)
    else:  # the most common positive layer count
        t = max((c for c in counts if c > 0), key=lambda c: (counts[c], c))
    lines = [f"{n} {m} {k} {t}"] + [f"{r1} {c1} {r2} {c2}" for r1, c1, r2, c2 in stamps]
    return "\n".join(lines) + "\n"


def main() -> None:
    out = Path(sys.argv[1])
    plans = [
        (1, 1, 1, "any", "all"),
        (100, 100, 100, "mixed", "zero"),
        (100, 100, 100, "any", "all"),           # T = K, nobody is under every stamp: 0
        (300, 300, 3000, "any", "mode"),
        (1, 300, 3000, "mixed", "max"),          # a single row
        (300, 300, 3000, "centre", "all"),
        (1000, 1000, 30000, "mixed", "mode"),    # first large case: slow.cpp must TLE here
        (1000, 1000, 100000, "any", "mode"),
        (1000, 1000, 100000, "short", "zero"),
        (1000, 1000, 50000, "centre", "all"),
    ]
    for index, (n, m, k, kind, pick) in enumerate(plans, start=1):
        rng = random.Random(20261204 + 100 + index)
        (out / f"input{index:02d}.txt").write_text(case(rng, n, m, k, kind, pick), encoding="utf-8")


if __name__ == "__main__":
    main()
