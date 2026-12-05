#!/usr/bin/env python3
"""Testcase generator for lp_pfx02_layered_stamps.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N, M, K, Q <= 100; cases 4-6 N, M <= 300, K, Q <= 2,000; cases 7-10
N = M = 1,000. Case 7 has 3,000 stamps and 3,000 questions, a third of each
covering most of the screen, so painting and adding pixel by pixel (about 2e9
steps) must time out there. Case 8 stamps the whole screen 50,000 times with
w = 10^4 and asks the whole screen first: 5e14, far beyond int. Weights are
mixed in sign elsewhere, and all negative in case 10.
"""

import random
import sys
from pathlib import Path

W = 10**4


def span_pair(rng: random.Random, size: int, kind: str) -> tuple[int, int]:
    if kind == "wide":
        return rng.randint(1, max(1, size // 10)), rng.randint(size - size // 10, size)
    if kind == "short":
        lo = rng.randint(1, size)
        return lo, min(size, lo + rng.randint(0, 5))
    if kind == "full":
        return 1, size
    return tuple(sorted((rng.randint(1, size), rng.randint(1, size))))


def rect(rng: random.Random, n: int, m: int, kind: str) -> str:
    this = kind if kind != "mixed" else rng.choice(["wide", "short", "any"])
    r1, r2 = span_pair(rng, n, this)
    c1, c2 = span_pair(rng, m, this)
    return f"{r1} {c1} {r2} {c2}"


def weight(rng: random.Random, sign: str) -> int:
    if sign == "max":
        return W
    if sign == "neg":
        return -rng.randint(1, W)
    if sign == "small":
        return rng.randint(-3, 3)
    return rng.randint(-W, W)


def case(rng: random.Random, n: int, m: int, k: int, q: int, stamps: str, sign: str, asks: str) -> str:
    lines = [f"{n} {m} {k} {q}"]
    lines += [f"{rect(rng, n, m, stamps)} {weight(rng, sign)}" for _ in range(k)]
    lines.append(f"1 1 {n} {m}")  # the whole screen first
    lines += [rect(rng, n, m, asks) for _ in range(q - 1)]
    return "\n".join(lines) + "\n"


def main() -> None:
    out = Path(sys.argv[1])
    plans = [
        (1, 1, 1, 1, "any", "mix", "any"),
        (100, 100, 100, 100, "mixed", "mix", "mixed"),
        (1, 100, 100, 100, "mixed", "max", "mixed"),           # a single row, all +10^4
        (300, 300, 2000, 2000, "any", "mix", "any"),
        (300, 1, 2000, 2000, "mixed", "neg", "mixed"),         # a single column, all negative
        (300, 300, 2000, 2000, "mixed", "small", "mixed"),
        (1000, 1000, 3000, 3000, "mixed", "mix", "mixed"),     # first large case: slow.cpp must TLE here
        (1000, 1000, 50000, 1000, "full", "max", "any"),       # the largest total
        (1000, 1000, 50000, 50000, "any", "mix", "mixed"),
        (1000, 1000, 20000, 20000, "wide", "neg", "any"),
    ]
    for index, (n, m, k, q, stamps, sign, asks) in enumerate(plans, start=1):
        rng = random.Random(20261204 + 300 + index)
        (out / f"input{index:02d}.txt").write_text(case(rng, n, m, k, q, stamps, sign, asks), encoding="utf-8")


if __name__ == "__main__":
    main()
