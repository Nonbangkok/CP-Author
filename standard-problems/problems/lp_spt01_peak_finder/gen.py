#!/usr/bin/env python3
"""Testcase generator for lp_spt01_peak_finder (Peak Finder).

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N, Q <= 1,000; cases 4-6 N, Q <= 5,000; cases 7-10 N <= 2*10^5,
Q <= 10^5. Heights are 0..10^4 and many cases use a tiny range of heights, so
the highest post is tied inside most queries and the leftmost tie must win,
also when the tied posts sit in the overlap of the two halves or only in the
right half. Covers every [l, r] of a small array, N = 1, all heights equal,
plateaus, staircases (the leftmost post of a plateau), l = r, the full range,
and query lengths 2^k - 1, 2^k, 2^k + 1 on N = 2^17 + 1 (the top table
level). Case 7 (the largest) has N = 2*10^5, Q = 10^5 and long ranges: the
scan-every-post slow.cpp needs about 10^10 steps there and must time out.
Testcases must fit the harness's 6 MiB budget, so only case 7 is full size.
"""

import random
import sys
from pathlib import Path

MAX_N = 200_000
MAX_Q = 100_000
MAX_H = 10_000

Case = tuple[list[int], list[tuple[int, int]]]


def rand_queries(rng: random.Random, n: int, q: int) -> list[tuple[int, int]]:
    out = []
    for _ in range(q):
        r = rng.random()
        if r < 0.1:
            l = rng.randint(1, n)
            out.append((l, l))                                   # one post
        elif r < 0.15:
            out.append((1, n))                                   # whole trail
        elif r < 0.45:
            ln = rng.randint(1, min(n, 64))                      # short range
            l = rng.randint(1, n - ln + 1)
            out.append((l, l + ln - 1))
        else:
            l, r2 = sorted((rng.randint(1, n), rng.randint(1, n)))
            out.append((l, r2))
    return out


def hand() -> Case:
    h = [3, 7, 2, 7, 5, 1, 7, 4, 7, 0, 6, 6]
    n = len(h)
    return h, [(l, r) for l in range(1, n + 1) for r in range(l, n + 1)]


def single() -> Case:
    return [MAX_H], [(1, 1)]


def rand_case(seed: int, n: int, q: int, hi: int) -> Case:
    rng = random.Random(seed)
    return [rng.randint(0, hi) for _ in range(n)], rand_queries(rng, n, q)


def all_equal(seed: int, n: int, q: int) -> Case:
    rng = random.Random(seed)
    return [4321] * n, rand_queries(rng, n, q)


def mountain(seed: int, n: int, q: int) -> Case:
    """Up to a long summit plateau, down, then up to a second summit of the
    same height: the first summit post must win over the second."""
    rng = random.Random(seed)
    h: list[int] = []
    level = 0
    peak = 900
    while len(h) < n:
        part = len(h) * 4 // n
        if part in (0, 2):
            level = min(peak, level + rng.randint(0, 2))
        else:
            level = max(0, level - rng.randint(0, 2))
        h.append(level)
    h = h[:n]
    return h, rand_queries(rng, n, q)


def long_ranges(seed: int, n: int, q: int, hi: int) -> Case:
    rng = random.Random(seed)
    h = [rng.randint(0, hi) for _ in range(n)]
    queries = []
    for _ in range(q):
        if rng.random() < 0.9:
            queries.append((rng.randint(1, n // 3), rng.randint(2 * n // 3, n)))
        else:
            l, r = sorted((rng.randint(1, n), rng.randint(1, n)))
            queries.append((l, r))
    return h, queries


def runs(seed: int, n: int, q: int) -> Case:
    """Long equal runs over few heights: ties everywhere, also across the
    overlap of the two halves of a query."""
    rng = random.Random(seed)
    h: list[int] = []
    while len(h) < n:
        h += [rng.randint(0, 20)] * rng.randint(1, 2000)
    h = h[:n]
    return h, rand_queries(rng, n, q)


def staircase(seed: int, n: int, q: int) -> Case:
    """Non-decreasing in steps of 37 equal posts up to the middle, then
    non-increasing: the answer is the first post of a step."""
    rng = random.Random(seed)
    half = n // 2
    h = [min(MAX_H, i // 37) for i in range(half)]
    h += [max(0, h[-1] - (i // 23)) for i in range(n - half)]
    return h, rand_queries(rng, n, q)


def powers_of_two(seed: int, q: int) -> Case:
    rng = random.Random(seed)
    n = (1 << 17) + 1
    h = [rng.randint(0, 50) for _ in range(n)]
    queries = [(1, n), (2, n), (1, 1 << 17), (1, n - 1), (n, n)]
    while len(queries) < q:
        k = rng.randint(0, 17)
        ln = (1 << k) + rng.choice((-1, 0, 0, 1))
        ln = max(1, min(n, ln))
        l = rng.randint(1, n - ln + 1)
        queries.append((l, l + ln - 1))
    return h, queries


def validate(h: list[int], queries: list[tuple[int, int]], cap_n: int, cap_q: int) -> None:
    n = len(h)
    assert 1 <= n <= min(cap_n, MAX_N) and 1 <= len(queries) <= min(cap_q, MAX_Q)
    assert all(0 <= x <= MAX_H for x in h)
    assert all(1 <= l <= r <= n for l, r in queries)


def main() -> None:
    out = Path(sys.argv[1])
    cases: list[tuple[Case, int, int]] = []

    # --- subtask 1: N, Q <= 1,000
    cases.append((hand(), 1000, 1000))
    cases.append((single(), 1000, 1000))
    cases.append((rand_case(20261205 + 101, 1000, 1000, 3), 1000, 1000))

    # --- subtask 2: N, Q <= 5,000
    cases.append((rand_case(20261205 + 102, 5000, 5000, MAX_H), 5000, 5000))
    cases.append((all_equal(20261205 + 103, 5000, 5000), 5000, 5000))
    cases.append((mountain(20261205 + 104, 5000, 5000), 5000, 5000))

    # --- subtask 3: full
    cases.append((long_ranges(20261205 + 105, MAX_N, MAX_Q, MAX_H), MAX_N, MAX_Q))  # slow.cpp must TLE here
    cases.append((runs(20261205 + 106, 100_000, 10_000), MAX_N, MAX_Q))
    cases.append((staircase(20261205 + 107, 60_000, 10_000), MAX_N, MAX_Q))
    cases.append((powers_of_two(20261205 + 108, 10_000), MAX_N, MAX_Q))

    assert len(cases) == 10
    for index, ((h, queries), cap_n, cap_q) in enumerate(cases, start=1):
        validate(h, queries, cap_n, cap_q)
        lines = [f"{len(h)} {len(queries)}", " ".join(map(str, h))]
        lines += [f"{l} {r}" for l, r in queries]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
