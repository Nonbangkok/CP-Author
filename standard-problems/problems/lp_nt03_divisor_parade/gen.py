#!/usr/bin/env python3
"""Testcase generator for lp_nt03_divisor_parade.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N <= 1,000; cases 4-6 N <= 10^4; cases 7-10 N <= 3 * 10^5, and
a_i <= 10^7 everywhere. slow.cpp trial-divides up to sqrt(a_i), about 3,000
steps for a prime near 10^7 or a product of two primes near 3,000. Case 4 is
its worst case inside subtask 2 (10^4 such numbers); case 7, the largest
(N = 3 * 10^5 of them), must time out. Case 8 is numbers with many divisors
(products of small primes, up to 448 divisors), case 9 random values, case 10
perfect squares, prime powers, 1 and 10^7.
"""

import random
import sys
from math import isqrt
from pathlib import Path

TOP = 10**7


def primes_upto(limit: int) -> list[int]:
    mark = bytearray([1]) * (limit + 1)
    mark[0] = mark[1] = 0
    for i in range(2, isqrt(limit) + 1):
        if mark[i]:
            mark[i * i::i] = bytes(len(range(i * i, limit + 1, i)))
    return [i for i in range(limit + 1) if mark[i]]


PRIMES = primes_upto(10**4)
BIG_PRIMES: list[int] = []  # primes in [9.9 * 10^6, 10^7], filled by main()
NEAR_ROOT = [p for p in PRIMES if 2900 <= p <= 3400]


def is_prime(x: int) -> bool:
    if x < 2:
        return False
    for p in PRIMES:
        if p * p > x:
            return True
        if x % p == 0:
            return False
    return True


def hard(rng: random.Random) -> int:
    """A number slow.cpp must trial-divide almost all the way to sqrt(10^7)."""
    kind = rng.randrange(10)
    if kind < 7:
        return rng.choice(BIG_PRIMES)
    p = rng.choice(NEAR_ROOT)
    if kind == 7 and p * p <= TOP:
        return p * p
    q = rng.choice([x for x in NEAR_ROOT if x * p <= TOP] or [2])
    return p * q


def rich(rng: random.Random) -> int:
    """A product of small primes: many divisors, many square divisors."""
    x = 1
    for p in rng.sample(PRIMES[:8], rng.randint(1, 8)):
        while x * p <= TOP and rng.random() < 0.7:
            x *= p
    return x


def square_like(rng: random.Random) -> int:
    kind = rng.randrange(3)
    if kind == 0:
        return rng.randint(1, isqrt(TOP)) ** 2
    if kind == 1:  # a prime power
        p = rng.choice(PRIMES[:30])
        x = p
        while x * p <= TOP and rng.random() < 0.8:
            x *= p
        return x
    p = rng.choice(PRIMES[:10])  # a square times one more prime
    return rng.randint(1, isqrt(TOP // p)) ** 2 * p


def value(rng: random.Random, top: int, kind: str) -> int:
    if kind == "mixed":
        kind = rng.choice(["any", "hard", "rich", "square"])
    if kind == "hard":
        return hard(rng)
    if kind == "rich":
        return rich(rng)
    if kind == "square":
        return square_like(rng)
    return rng.randint(1, top)


def case(rng: random.Random, n: int, top: int, kind: str, first: list[int]) -> str:
    vals = list(first)
    while len(vals) < n:
        vals.append(value(rng, top, kind))
    return f"{n}\n{' '.join(map(str, vals[:n]))}\n"


def main() -> None:
    BIG_PRIMES.extend(x for x in range(9_900_001, TOP + 1, 2) if is_prime(x))
    out = Path(sys.argv[1])
    plans = [
        (8, 100, "any", [1, 2, 4, 12, 36, 97, 100, 64]),
        (1000, TOP, "mixed", [TOP, 9999991]),
        (1000, 1000, "any", [1, 1000, 720, 997, 961, 512]),
        (10000, TOP, "hard", [9999991]),                # slow.cpp's worst case in subtask 2
        (10000, TOP, "any", [1]),
        (10000, TOP, "square", [TOP, 3137 * 3137]),
        (300000, TOP, "hard", [9999991]),               # the largest case: slow.cpp must time out
        (30000, TOP, "rich", [8648640, 7207200, 6486480]),
        (30000, TOP, "any", [TOP, 1]),
        (10000, TOP, "mixed", [1, TOP, 2**23, 3**14, 9998244]),
    ]
    for index, (n, top, kind, first) in enumerate(plans, start=1):
        rng = random.Random(20261207 + index)
        (out / f"input{index:02d}.txt").write_text(case(rng, n, top, kind, first), encoding="utf-8")


if __name__ == "__main__":
    main()
