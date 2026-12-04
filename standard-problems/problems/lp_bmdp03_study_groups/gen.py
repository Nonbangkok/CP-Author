#!/usr/bin/env python3
"""Testcase generator for lp_bmdp03_study_groups.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N <= 6; cases 4-6 N <= 9; cases 7-10 N <= 13. Covers N = 1, G = 1
(answer 0), every pair 10^6 with G = N (the largest answer, 78 * 10^6, one
group), hidden cliques of friends a little larger than G (the cap decides who
is left out), random mixed signs, and N = 13 with G = 6 and mostly positive
mixed signs, so the cap binds on a full-size random case too (sample 2 covers
every pair negative). slow.cpp lists every split: case 6 (N = 9, G = 9, Bell(9) =
21,147 splits) is its heaviest before subtask 3, and case 7 (N = 13, G = 13,
Bell(13) = 27,644,437 splits) must time out.
"""

import random
import sys
from pathlib import Path

MAX_N = 13
MAX_S = 10**6

Matrix = list[list[int]]


def symmetric(n: int, value) -> Matrix:
    s = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            s[i][j] = s[j][i] = value(i, j)
    return s


def random_mixed(rng: random.Random, n: int, lo: int, hi: int) -> Matrix:
    return symmetric(n, lambda i, j: rng.randint(lo, hi))


def cliques(rng: random.Random, n: int, size: int) -> Matrix:
    """Students split into hidden cliques of `size` (bigger than G), strong
    positive pairs inside a clique, negative pairs across, a little noise."""
    label = [k // size for k in range(n)]
    rng.shuffle(label)
    return symmetric(n, lambda i, j: rng.randint(3 * 10**5, MAX_S) if label[i] == label[j]
                     else rng.randint(-MAX_S, 2 * 10**4))


def main() -> None:
    out = Path(sys.argv[1])
    cases: list[tuple[int, Matrix, int]] = []

    # --- subtask 1: N <= 6
    cases.append((1, [[0]], 6))
    rng = random.Random(20261204 + 621)
    cases.append((2, random_mixed(rng, 5, -20, 20), 6))
    rng = random.Random(20261204 + 622)
    cases.append((6, random_mixed(rng, 6, -MAX_S, MAX_S), 6))

    # --- subtask 2: N <= 9
    rng = random.Random(20261204 + 623)
    cases.append((3, cliques(rng, 8, 4), 9))
    rng = random.Random(20261204 + 624)
    cases.append((1, random_mixed(rng, 9, -MAX_S, MAX_S), 9))        # G = 1: answer 0
    rng = random.Random(20261204 + 625)
    cases.append((9, random_mixed(rng, 9, -MAX_S, MAX_S), 9))

    # --- subtask 3: N <= 13
    rng = random.Random(20261204 + 626)
    cases.append((MAX_N, random_mixed(rng, MAX_N, -MAX_S, MAX_S), MAX_N))   # slow.cpp must TLE here
    cases.append((MAX_N, symmetric(MAX_N, lambda i, j: MAX_S), MAX_N))      # one group: 78 * 10^6
    rng = random.Random(20261204 + 627)
    cases.append((4, cliques(rng, MAX_N, 5), MAX_N))
    rng = random.Random(20261204 + 628)
    cases.append((6, random_mixed(rng, MAX_N, -4 * 10**5, MAX_S), MAX_N))   # mixed, mostly positive: the cap binds

    assert len(cases) == 10
    for index, (g, s, cap) in enumerate(cases, start=1):
        n = len(s)
        assert 1 <= g <= n <= cap <= MAX_N
        for i in range(n):
            assert len(s[i]) == n and s[i][i] == 0
            for j in range(n):
                assert s[i][j] == s[j][i] and -MAX_S <= s[i][j] <= MAX_S
        lines = [f"{n} {g}"] + [" ".join(map(str, row)) for row in s]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
