#!/usr/bin/env python3
"""Testcase generator for lp_idp02_palindrome_cuts.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N <= 15; cases 4-6 N <= 200; cases 7-10 N <= 3000. Covers N = 1,
strings glued together from random palindromes (long pieces that overlap
their neighbours, so "cut off the longest palindrome at the front" is wrong),
random strings over two or three letters (many short palindromes), and a
string that is almost all 'a' with a few other letters (most candidate pieces
are long near-palindromes; at N = 3000 only two letters are not 'a', so
slow.cpp's letter-by-letter checks run long), and the all-'a' string at
N = 3000 (answer 1, every substring a palindrome). Every case after N = 1
except the all-'a' one defeats the longest-front-palindrome greedy. slow.cpp
checks each candidate piece letter by letter: case 7 (almost all 'a',
N = 3000) must time out. Case 10 (all 'a', about 4.5 * 10^6 palindromic
substrings, the worst possible) is solution.py's heaviest input.
"""

import random
import sys
from pathlib import Path

MAX_N = 3000


def random_string(rng: random.Random, n: int, letters: str) -> str:
    return "".join(rng.choice(letters) for _ in range(n))


def glued_palindromes(rng: random.Random, n: int, letters: str, longest: int) -> str:
    """Random palindromes of length 1..longest glued end to end, cut to n."""
    parts: list[str] = []
    total = 0
    while total < n:
        half = random_string(rng, rng.randint(0, longest // 2), letters)
        middle = rng.choice(letters) if rng.random() < 0.5 else ""
        piece = half + middle + half[::-1] or rng.choice(letters)
        parts.append(piece)
        total += len(piece)
    return "".join(parts)[:n]


def almost_one_letter(rng: random.Random, n: int, others: int) -> str:
    """All 'a' except `others` random positions that get 'b' or 'c'."""
    s = ["a"] * n
    for i in rng.sample(range(n), others):
        s[i] = rng.choice("bc")
    return "".join(s)


def main() -> None:
    out = Path(sys.argv[1])
    cases: list[tuple[str, int]] = []

    # --- subtask 1: N <= 15
    cases.append(("q", 15))
    rng = random.Random(20261204 + 802)
    cases.append((glued_palindromes(rng, 9, "ab", 5), 15))
    rng = random.Random(20261204 + 722)
    cases.append((random_string(rng, 15, "abc"), 15))

    # --- subtask 2: N <= 200
    rng = random.Random(20261204 + 723)
    cases.append((glued_palindromes(rng, 200, "ab", 30), 200))
    rng = random.Random(20261204 + 724)
    cases.append((random_string(rng, 200, "ab"), 200))
    rng = random.Random(20261204 + 736)
    cases.append((almost_one_letter(rng, 200, 6), 200))

    # --- subtask 3: N <= 3000
    rng = random.Random(20261204 + 756)
    cases.append((almost_one_letter(rng, MAX_N, 2), MAX_N))           # slow.cpp must TLE here
    rng = random.Random(20261204 + 727)
    cases.append((glued_palindromes(rng, MAX_N, "abc", 300), MAX_N))
    rng = random.Random(20261204 + 728)
    cases.append((random_string(rng, MAX_N, "ab"), MAX_N))
    cases.append(("a" * MAX_N, MAX_N))                                 # all 'a': answer 1

    assert len(cases) == 10
    for index, (s, cap) in enumerate(cases, start=1):
        assert 1 <= len(s) <= cap <= MAX_N
        assert all("a" <= ch <= "z" for ch in s)
        text = f"{len(s)}\n{s}\n"
        (out / f"input{index:02d}.txt").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
