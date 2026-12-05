#!/usr/bin/env python3
"""Testcase generator for lp_dcdp02_sewing_strips (Sewing Strips).

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N <= 100; cases 4-6 N <= 500; cases 7-10 N = 3,000.
Weight kinds: "random" over the whole range; "tiny" (1..3, so many seams tie
and the best split is far from unique); "rising" (sorted, so the best last
seam drifts to one side); "waves" (light and heavy stretches); "max" (every
strip at 10^6, the largest answer, about 10^14). Case 7 is the first full
case and must time out an O(N^3) dp.
"""

import random
import sys
from pathlib import Path

MAX_N = 3000
MAX_A = 10**6


def weights(rng: random.Random, n: int, kind: str) -> list[int]:
    if kind == "random":
        return [rng.randint(1, MAX_A) for _ in range(n)]
    if kind == "tiny":
        return [rng.randint(1, 3) for _ in range(n)]
    if kind == "rising":
        return sorted(rng.randint(1, MAX_A) for _ in range(n))
    if kind == "waves":
        out: list[int] = []
        while len(out) < n:
            lo, hi = (1, 1_000) if rng.random() < 0.5 else (500_000, MAX_A)
            out += [rng.randint(lo, hi) for _ in range(rng.randint(1, 60))]
        return out[:n]
    if kind == "max":
        return [MAX_A] * n
    raise ValueError(kind)


def main() -> None:
    out = Path(sys.argv[1])
    plans = [  # (n, weights)
        (8, "random"),
        (60, "tiny"),
        (100, "waves"),
        (300, "rising"),
        (500, "random"),
        (500, "max"),
        (MAX_N, "random"),
        (MAX_N, "tiny"),
        (MAX_N, "waves"),
        (MAX_N, "max"),
    ]
    for index, (n, kind) in enumerate(plans, start=1):
        rng = random.Random(20261205 + 90 * index)
        a = weights(rng, n, kind)
        assert 1 <= n <= MAX_N and len(a) == n and all(1 <= x <= MAX_A for x in a)
        text = f"{n}\n" + " ".join(map(str, a)) + "\n"
        (out / f"input{index:02d}.txt").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
