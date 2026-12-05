#!/usr/bin/env python3
"""Testcase generator for lp_sa01_banner_pieces (Banner Pieces).

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N <= 300; cases 4-6 N <= 3,000; cases 7-10 N = 200,000.
The string families are the ones a suffix array finds hard or easy to get
wrong (Review Focus 5):
  * case 1 is N = 1 with A = B = 1 (answer 1 and 0);
  * cases 4 (N = 3,000) and 10 (N = 200,000) are one letter repeated, so
    every rank stays tied until the last doubling round and the LCP array
    is N-1, N-2, ..., 1;
  * cases 3 and 8 are prefixes of the Fibonacci word (abaababaabaab...),
    whose long repeats nest inside each other;
  * cases 6 and 9 repeat a random block with a few letters changed.
A and B are stated per case: A = 1, B = N in cases 3, 6, 7, 8 and 10
(case 7 has X about 2 * 10^10 and case 8 has both X and Y above 2^31,
so a 32-bit counter fails), a single length (A = B) in case 5 and a
middle window elsewhere. Case 7 is the first full case and must time out
the O(N^2) all-pairs comparison.
"""

import random
import sys
from pathlib import Path

MAX_N = 200_000


def fibonacci_word(n: int) -> str:
    a, b = "a", "ab"
    while len(b) < n:
        a, b = b, b + a
    return b[:n]


def make(rng: random.Random, n: int, kind: str) -> str:
    if kind == "single":
        return rng.choice("abcdefghijklmnopqrstuvwxyz")
    if kind.startswith("random:"):
        alphabet = kind.split(":", 1)[1]
        return "".join(rng.choice(alphabet) for _ in range(n))
    if kind.startswith("same:"):
        return kind.split(":", 1)[1] * n
    if kind == "fib":
        return fibonacci_word(n)
    if kind.startswith("periodic:"):           # periodic:<alphabet>:<block>:<changes>
        _, alphabet, block, changes = kind.split(":")
        unit = "".join(rng.choice(alphabet) for _ in range(int(block)))
        s = list((unit * (n // len(unit) + 1))[:n])
        for _ in range(int(changes)):
            s[rng.randrange(n)] = rng.choice(alphabet)
        return "".join(s)
    raise ValueError(kind)


def check(n: int, A: int, B: int, s: str) -> None:
    assert 1 <= n <= MAX_N and len(s) == n
    assert 1 <= A <= B <= n
    assert all("a" <= c <= "z" for c in s)


def main() -> None:
    out = Path(sys.argv[1])
    n7 = MAX_N
    plans = [  # (n, A, B, kind)
        (1, 1, 1, "single"),
        (300, 3, 40, "random:ab"),
        (300, 1, 300, "fib"),
        (3000, 1000, 3000, "same:a"),
        (3000, 3, 3, "random:abcdefghijklmnopqrstuvwxyz"),
        (3000, 1, 3000, "periodic:abc:37:6"),
        (n7, 1, n7, "random:ab"),
        (n7, 1, n7, "fib"),
        (n7, 500, 150_000, "periodic:acgt:1000:40"),
        (n7, 1, n7, "same:z"),
    ]
    for index, (n, A, B, kind) in enumerate(plans, start=1):
        rng = random.Random(20261205 + 80 * index)
        s = make(rng, n, kind)
        check(n, A, B, s)
        text = f"{n} {A} {B}\n{s}\n"
        (out / f"input{index:02d}.txt").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
