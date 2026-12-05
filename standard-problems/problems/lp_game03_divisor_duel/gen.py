#!/usr/bin/env python3
"""Testcase generator for lp_game03_divisor_duel (Divisor Duel).

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 piles <= 100; cases 4-6 piles <= 5,000; cases 7-10 piles <= 2 * 10^5,
total piles per file <= 2 * 10^5.
The generator computes the Grundy values itself. Most even pile sizes have
g(s) = v2(s) (the power of two in s), which is the known answer of the game
where taking 1 stone is also allowed; the exceptions are sizes whose odd part
is small (8, 12, 16, 24, 32, ...). Cases 2 to 9 mix
  * "balanced" tests, whose last pile is picked so the XOR is 0 (Second wins),
  * random tests (mostly First),
  * piles drawn from the exceptions, so g = v2(s) gives wrong answers.
Case 1 is every single pile from 1 to 100; case 10 is 60,000 one-pile rounds,
half of them exceptions. Case 7 is the first full-size case
and holds a pile of 2 * 10^5 stones: trying every d for every s up to it
needs about 2 * 10^10 steps and must time out.
"""

import random
import sys
from pathlib import Path

MAX_A = 200_000
MAX_TOTAL = 200_000


def grundy(cap: int) -> list[int]:
    divs = [[] for _ in range(cap + 1)]
    for d in range(2, cap // 2 + 1):
        for s in range(2 * d, cap + 1, d):
            divs[s].append(d)
    g = [0] * (cap + 1)
    for s in range(1, cap + 1):
        seen = {g[s - d] for d in divs[s]}
        m = 0
        while m in seen:
            m += 1
        g[s] = m
    return g


G = grundy(MAX_A)


def v2(s: int) -> int:
    return (s & -s).bit_length() - 1


def make_tests(rng: random.Random, cap: int, total: int, max_n: int, balanced: float, special: float):
    by_value: dict[int, list[int]] = {}
    for s in range(1, cap + 1):
        by_value.setdefault(G[s], []).append(s)
    exceptions = [s for s in range(2, cap + 1, 2) if G[s] != v2(s)]

    def pile() -> int:
        if rng.random() < special:
            return rng.choice(exceptions)
        return rng.randint(1, cap)

    tests = []
    used = 0
    while used < total:
        n = min(rng.randint(1, max_n), total - used)
        piles = [pile() for _ in range(n)]
        if rng.random() < balanced and n >= 2:
            x = 0
            for s in piles[:-1]:
                x ^= G[s]
            if x in by_value:
                piles[-1] = rng.choice(by_value[x])
        tests.append(piles)
        used += n
    return tests


def check(tests, cap) -> None:
    assert 1 <= len(tests) and sum(len(p) for p in tests) <= MAX_TOTAL
    for piles in tests:
        assert len(piles) >= 1
        assert all(1 <= s <= cap <= MAX_A for s in piles)


def main() -> None:
    out = Path(sys.argv[1])
    cases = []
    cases.append(([[s] for s in range(1, 101)], 100))
    plans = [  # (seed, cap, total piles, max piles per test, share balanced, share exceptions)
        (2, 100, 400, 5, 0.5, 0.3), (3, 100, 2000, 12, 0.5, 0.4),
        (4, 5000, 20_000, 8, 0.5, 0.3), (5, 5000, 30_000, 3, 0.6, 0.5), (6, 4999, 20_000, 50, 0.5, 0.2),
        (7, MAX_A, MAX_TOTAL, 6, 0.5, 0.3), (8, MAX_A, 120_000, 2, 0.6, 0.6),
        (9, MAX_A, 60_000, 2000, 0.5, 0.1), (10, MAX_A, 60_000, 1, 0.0, 0.5),
    ]
    for seed, cap, total, max_n, balanced, special in plans:
        rng = random.Random(1300 + seed)
        tests = make_tests(rng, cap, total, max_n, balanced, special)
        if seed == 7:
            tests[0] = [MAX_A] + tests[0][1:]
        cases.append((tests, cap))
    for index, (tests, cap) in enumerate(cases, start=1):
        check(tests, cap)
        lines = [str(len(tests))]
        for piles in tests:
            lines.append(str(len(piles)))
            lines.append(" ".join(map(str, piles)))
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
