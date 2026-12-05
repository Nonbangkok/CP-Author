#!/usr/bin/env python3
"""Testcase generator for lp_sa02_echo_phrase (Echo Phrase).

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N <= 300; cases 4-6 N <= 3,000; cases 7-10 N = 200,000.
The string families (Review Focus 5):
  * case 1 is N = 1 (one answer: 1);
  * cases 4 (N = 3,000) and 10 (N = 200,000) are one letter repeated:
    every length L occurs N - L + 1 times with overlaps, so the answer for
    K is N - K + 1 (a count of non-overlapping copies gets these wrong),
    and the LCP array N-1, N-2, ..., 1 nests every run inside the next;
  * cases 3 and 8 are prefixes of the Fibonacci word (abaababaabaab...);
  * cases 5 and 9 repeat a random block with a few letters changed, so
    long repeats sit next to short ones;
  * case 6 is mostly 'a' with rare 'b', long runs of different lengths.
The answer for K = 1 (all distinct substrings) is about 2 * 10^10 in
case 7 and about 10^10 in case 8, so 32-bit counters fail. Case 7 is the
first full case and must time out the O(N^2) all-pairs comparison.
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
    if kind == "runs":                         # mostly 'a', a 'b' about every 30
        return "".join("b" if rng.random() < 1 / 30 else "a" for _ in range(n))
    raise ValueError(kind)


def check(n: int, s: str) -> None:
    assert 1 <= n <= MAX_N and len(s) == n
    assert all("a" <= c <= "z" for c in s)


def main() -> None:
    out = Path(sys.argv[1])
    plans = [  # (n, kind)
        (1, "single"),
        (300, "random:ab"),
        (300, "fib"),
        (3000, "same:a"),
        (3000, "periodic:abc:37:6"),
        (3000, "runs"),
        (MAX_N, "random:ab"),
        (MAX_N, "fib"),
        (MAX_N, "periodic:abc:450:30"),
        (MAX_N, "same:e"),
    ]
    for index, (n, kind) in enumerate(plans, start=1):
        rng = random.Random(20261205 + 90 * index)
        s = make(rng, n, kind)
        check(n, s)
        (out / f"input{index:02d}.txt").write_text(f"{n}\n{s}\n", encoding="utf-8")


if __name__ == "__main__":
    main()
