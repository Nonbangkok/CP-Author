#!/usr/bin/env python3
"""Testcase generator for lp_nt02_prime_stretch.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 r <= 1,000 and Q <= 1,000; cases 4-6 r <= 10^5 and Q <= 50; cases
7-10 r <= 5 * 10^6. slow.cpp trial-divides every number of every walk: case 4
(fifty walks over all of [1, 10^5]) is its worst case inside subtask 2, and the
first walk of case 7 alone, all of [1, 5 * 10^6], must time out. Case 8 is the
largest (Q = 2 * 10^5). Cases 9-10 add short walks, single posts (1, a prime,
a composite), walks inside long prime gaps (answer 0) and walks touching
5 * 10^6.
"""

import random
import sys
from pathlib import Path

TOP = 5 * 10**6


def walk(rng: random.Random, top: int, kind: str) -> tuple[int, int]:
    if kind == "mixed":
        kind = rng.choice(["any", "short", "point", "wide", "edge"])
    if kind == "wide":
        return rng.randint(1, max(1, top // 10)), rng.randint(top - top // 10, top)
    if kind == "short":
        l = rng.randint(1, top)
        return l, min(top, l + rng.randint(0, 100))
    if kind == "point":
        x = rng.randint(1, top)
        return x, x
    if kind == "edge":  # walks that touch post 1 or the last post
        x = rng.randint(1, top)
        return (1, x) if rng.random() < 0.5 else (x, top)
    l, r = sorted((rng.randint(1, top), rng.randint(1, top)))
    return l, r


def case(rng: random.Random, q: int, top: int, kind: str, first: list[tuple[int, int]]) -> str:
    walks = list(first)
    while len(walks) < q:
        walks.append(walk(rng, top, kind))
    return f"{q}\n" + "".join(f"{l} {r}\n" for l, r in walks[:q])


def main() -> None:
    out = Path(sys.argv[1])
    # 4652353 .. 4652507 is a prime gap: every post strictly between them is composite
    gaps = [(4652354, 4652506), (1328, 1360), (4652353, 4652353), (4999999, 4999999), (4999963, TOP)]
    plans = [
        (6, 30, "any", [(1, 1), (1, 2), (2, 2), (4, 4), (1, 30), (24, 28)]),
        (1000, 1000, "mixed", [(1, 1000)]),
        (1000, 1000, "short", [(1000, 1000), (997, 1000), (1, 1000)]),
        (50, 10**5, "any", [(1, 10**5)] * 50),               # slow.cpp's worst case in subtask 2
        (50, 10**5, "mixed", [(99990, 10**5)]),
        (50, 10**5, "short", [(1, 1), (99991, 99991)]),
        (20, TOP, "wide", [(1, TOP)]),                        # slow.cpp must time out here
        (200000, TOP, "mixed", [(1, TOP)]),                   # the largest case
        (20000, TOP, "short", gaps),
        (20000, TOP, "mixed", [(TOP, TOP), (1, 1), (2, 2), (1, TOP)]),
    ]
    for index, (q, top, kind, first) in enumerate(plans, start=1):
        rng = random.Random(20261206 + index)
        (out / f"input{index:02d}.txt").write_text(case(rng, q, top, kind, first), encoding="utf-8")


if __name__ == "__main__":
    main()
