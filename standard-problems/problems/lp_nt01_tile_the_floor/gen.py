#!/usr/bin/env python3
"""Testcase generator for lp_nt01_tile_the_floor.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 a, b <= 1,000; cases 4-6 a, b <= 10^6 with Q <= 100; cases 7-10
a, b <= 10^9. slow.cpp tries every side from min(a, b) downward, so a coprime
pair near 10^9 costs it about 10^9 steps: case 7 starts with such pairs and
must time out. Case 4 is slow.cpp's worst case inside subtask 2 (100 coprime
pairs near 10^6). Case 8 is the largest (Q = 10^5, values up to 10^9) and
starts with 10^9 and 10^9 - 1, whose lcm 999999999000000000 is far beyond int.
Case 10 adds consecutive Fibonacci numbers (Euclid's slowest inputs), powers of
two, equal pairs and pairs where one side divides the other.
"""

import random
import sys
from pathlib import Path

LIMIT = 10**9


def shared(rng: random.Random, top: int) -> tuple[int, int]:
    """A pair with a common factor g > 1 more often than random pairs have."""
    g = rng.randint(1, max(1, top // rng.randint(1, 1000)))
    x, y = rng.randint(1, top // g), rng.randint(1, top // g)
    return g * x, g * y


def coprime_near(rng: random.Random, top: int) -> tuple[int, int]:
    """Two neighbours near the top: always coprime, slowest for slow.cpp."""
    a = rng.randint(max(2, top - 1000), top)
    return (a, a - 1) if rng.random() < 0.5 else (a - 1, a)


def special(rng: random.Random, top: int) -> tuple[int, int]:
    kind = rng.randrange(5)
    if kind == 0:  # consecutive Fibonacci numbers
        fib = [1, 2]
        while fib[-1] + fib[-2] <= top:
            fib.append(fib[-1] + fib[-2])
        i = rng.randrange(1, len(fib))
        return fib[i], fib[i - 1]
    if kind == 1:  # powers of two
        hi = top.bit_length() - 1
        return 1 << rng.randint(0, hi), 1 << rng.randint(0, hi)
    if kind == 2:  # equal sides
        a = rng.randint(1, top)
        return a, a
    if kind == 3:  # one side divides the other
        a = rng.randint(1, max(1, top // 1000))
        return a, a * rng.randint(1, top // a)
    return rng.randint(1, top), rng.randint(1, top)


def pair(rng: random.Random, top: int, kind: str) -> tuple[int, int]:
    if kind == "mixed":
        kind = rng.choice(["random", "shared", "coprime", "special"])
    if kind == "shared":
        return shared(rng, top)
    if kind == "coprime":
        return coprime_near(rng, top)
    if kind == "special":
        return special(rng, top)
    return rng.randint(1, top), rng.randint(1, top)


def case(rng: random.Random, q: int, top: int, kind: str, first: list[tuple[int, int]]) -> str:
    pairs = list(first)
    while len(pairs) < q:
        pairs.append(pair(rng, top, kind))
    return f"{q}\n" + "".join(f"{a} {b}\n" for a, b in pairs[:q])


def main() -> None:
    out = Path(sys.argv[1])
    plans = [
        (6, 1000, "random", [(1, 1), (1, 1000), (1000, 1000), (997, 991), (1000, 999), (840, 360)]),
        (1000, 1000, "shared", [(1000, 999)]),
        (5000, 1000, "mixed", [(999, 1000)]),
        (100, 10**6, "coprime", [(10**6, 10**6 - 1)]),        # slow.cpp's worst case in subtask 2
        (100, 10**6, "shared", [(10**6, 10**6)]),
        (100, 10**6, "special", [(1, 10**6), (832040, 514229)]),
        (1000, LIMIT, "coprime", [(LIMIT - 1, LIMIT)]),         # slow.cpp must time out here
        (100000, LIMIT, "mixed", [(LIMIT, LIMIT - 1)]),         # the largest case, lcm near 10^18
        (10000, LIMIT, "shared", [(LIMIT, LIMIT), (LIMIT, 1)]),
        (10000, LIMIT, "special", [(701408733, 433494437), (1 << 29, 1 << 29), (1, 1)]),
    ]
    for index, (q, top, kind, first) in enumerate(plans, start=1):
        rng = random.Random(20261205 + index)
        (out / f"input{index:02d}.txt").write_text(case(rng, q, top, kind, first), encoding="utf-8")


if __name__ == "__main__":
    main()
