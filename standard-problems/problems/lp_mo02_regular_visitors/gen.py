#!/usr/bin/env python3
"""Testcase generator for lp_mo02_regular_visitors (Regular Visitors).

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N, Q <= 1,000; cases 4-6 N, Q <= 10^4; cases 7-10 N, Q <= 10^5.
2 <= K <= N, member numbers 1..10^5. Covers every [l, r] of a small log,
K = N (one member over the whole log), K just above and below a member's
count, long runs of one member, members that each appear exactly K times,
l = r, the full range, repeated questions, and an order that makes the left
pointer of Mo's algorithm jump across a whole block on every question.
Case 7 (the largest) has N = Q = 10^5 and random ranges (average length about
N / 3): the count-each-range slow.cpp needs about 3 * 10^9 steps and must time
out. Testcases must fit the harness's 6 MiB budget, so only case 7 is full
size.
"""

import random
import sys
from pathlib import Path

MAX_N = 100_000
MAX_Q = 100_000
MAX_A = 100_000

Case = tuple[int, list[int], list[tuple[int, int]]]


def rand_queries(rng: random.Random, n: int, q: int) -> list[tuple[int, int]]:
    out = []
    for _ in range(q):
        t = rng.random()
        if t < 0.05:
            l = rng.randint(1, n)
            out.append((l, l))                                  # one entry
        elif t < 0.08:
            out.append((1, n))                                  # whole log
        elif t < 0.25:
            ln = rng.randint(1, min(n, 50))                     # short range
            l = rng.randint(1, n - ln + 1)
            out.append((l, l + ln - 1))
        else:
            l, r = sorted((rng.randint(1, n), rng.randint(1, n)))
            out.append((l, r))
    return out


def hand() -> Case:
    a = [4, 7, 4, 2, 7, 7, 9, 4, 2, 9, 4, 4]
    n = len(a)
    return 2, a, [(l, r) for l in range(1, n + 1) for r in range(l, n + 1)]


def whole_log(seed: int, n: int, q: int) -> Case:
    """K = N: only a query on the whole log of one member answers 1."""
    rng = random.Random(seed)
    queries = rand_queries(rng, n, q - 3) + [(1, n), (1, n - 1), (2, n)]
    return n, [MAX_A] * n, queries


def rand_case(seed: int, n: int, q: int, k: int, hi: int) -> Case:
    rng = random.Random(seed)
    return k, [rng.randint(1, hi) for _ in range(n)], rand_queries(rng, n, q)


def runs(seed: int, n: int, q: int, k: int) -> Case:
    """Long runs of one member: a run's count crosses K inside many ranges."""
    rng = random.Random(seed)
    a: list[int] = []
    while len(a) < n:
        a += [rng.randint(1, 40)] * rng.randint(1, 3 * k)
    return k, a[:n], rand_queries(rng, n, q)


def exactly_k(seed: int, n: int, q: int, k: int) -> Case:
    """Every member appears exactly K times, shuffled: the whole log has
    n // K regulars and dropping any one entry loses one of them."""
    rng = random.Random(seed)
    members = rng.sample(range(1, MAX_A + 1), n // k)
    a = [m for m in members for _ in range(k)]
    a += [rng.choice(members) for _ in range(n - len(a))]
    rng.shuffle(a)
    queries = rand_queries(rng, n, q - 2) + [(1, n), (2, n)]
    return k, a, queries


def anti_mo(seed: int, n: int, q: int, k: int, hi: int) -> Case:
    """Inside each block of width n / sqrt(q), l alternates between the block's
    first and last entry and r is random: Mo's left pointer crosses the whole
    block on every question."""
    rng = random.Random(seed)
    a = [rng.randint(1, hi) for _ in range(n)]
    width = max(1, int(n / q ** 0.5))
    blocks = (n + width - 1) // width
    per = q // blocks + 1
    queries: list[tuple[int, int]] = []
    for blk in range(blocks):
        first, last = blk * width + 1, min(n, (blk + 1) * width)
        for j in range(per):
            l = first if j % 2 == 0 else last
            queries.append((l, rng.randint(l, n)))
    rng.shuffle(queries)
    return k, a, queries[:q]


def validate(case: Case, cap: int) -> None:
    k, a, queries = case
    n = len(a)
    assert 1 <= n <= min(cap, MAX_N) and 1 <= len(queries) <= min(cap, MAX_Q)
    assert 2 <= k <= n
    assert all(1 <= x <= MAX_A for x in a)
    assert all(1 <= l <= r <= n for l, r in queries)


def main() -> None:
    out = Path(sys.argv[1])
    seed = 20261205 + 500
    cases: list[tuple[Case, int]] = []

    # --- subtask 1: N, Q <= 1,000
    cases.append((hand(), 1000))
    cases.append((whole_log(seed + 1, 1000, 1000), 1000))
    cases.append((rand_case(seed + 2, 1000, 1000, 3, 30), 1000))

    # --- subtask 2: N, Q <= 10^4
    cases.append((rand_case(seed + 3, 10_000, 10_000, 2, 3000), 10_000))
    cases.append((runs(seed + 4, 10_000, 10_000, 50), 10_000))
    cases.append((exactly_k(seed + 5, 10_000, 10_000, 4), 10_000))

    # --- subtask 3: full
    cases.append((rand_case(seed + 6, MAX_N, MAX_Q, 3, 1000), MAX_N))  # slow.cpp must TLE here
    cases.append((anti_mo(seed + 7, MAX_N, 30_000, 2, 20_000), MAX_N))
    cases.append((exactly_k(seed + 8, 60_000, 20_000, 7), MAX_N))
    cases.append((runs(seed + 9, 50_000, 20_000, 300), MAX_N))

    assert len(cases) == 10
    for index, (case, cap) in enumerate(cases, start=1):
        validate(case, cap)
        k, a, queries = case
        lines = [f"{len(a)} {len(queries)} {k}", " ".join(map(str, a))]
        lines += [f"{l} {r}" for l, r in queries]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
