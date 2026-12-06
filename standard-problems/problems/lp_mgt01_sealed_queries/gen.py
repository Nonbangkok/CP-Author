#!/usr/bin/env python3
"""Testcase generator for lp_mgt01_sealed_queries (Sealed Queries).

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N, Q <= 1,000; cases 4-6 N, Q <= 5,000; cases 7-10 N, Q <= 10^5.
Prices and budgets are 1..10^9. The generator first picks every decoded query
(l, r, x), then answers all of them itself (offline, by increasing x, with a
Fenwick tree for the count and a max segment tree for the largest price <= x:
a different method from solution.cpp, so the two check each other), and only
then writes query j encoded with the count of query j - 1 (0 before the first
query). A solution that sorts or reorders the queries cannot decode them.
Covers N = 1, prices equal to the budget (counted), one above it (not
counted), budgets below every price (answer "0 -1", so the next key is 0),
budgets above every price (the count is the range length, so the key reaches
the top bits of N), all prices equal, sorted and mountain-shaped price rows,
l = r, the full range, and ranges of length 2^k - 1, 2^k, 2^k + 1.
Case 7 (the largest) has N = Q = 10^5 and long ranges: the scan-every-item
slow.cpp needs about 6 * 10^9 steps and must time out.
Testcases must fit the harness's 6 MiB budget, so only case 7 is full size.
"""

import random
import sys
from pathlib import Path

MAX_N = 100_000
MAX_Q = 100_000
MAX_A = 10**9

Query = tuple[int, int, int]
Case = tuple[list[int], list[Query]]


def answers(a: list[int], queries: list[Query]) -> list[tuple[int, int]]:
    """(count of a_j <= x on [l, r], largest such a_j or -1), offline."""
    n = len(a)
    fen = [0] * (n + 1)
    size = 1
    while size < n:
        size *= 2
    seg = [-1] * (2 * size)
    by_value = sorted(range(n), key=lambda i: a[i])
    order = sorted(range(len(queries)), key=lambda j: queries[j][2])
    res: list[tuple[int, int]] = [(0, -1)] * len(queries)
    p = 0
    for j in order:
        l, r, x = queries[j]
        while p < n and a[by_value[p]] <= x:
            i = by_value[p]
            k = i + 1
            while k <= n:
                fen[k] += 1
                k += k & -k
            v = i + size
            seg[v] = a[i]
            v //= 2
            while v:
                seg[v] = max(seg[2 * v], seg[2 * v + 1])
                v //= 2
            p += 1
        c = 0
        k = r
        while k > 0:
            c += fen[k]
            k -= k & -k
        k = l - 1
        while k > 0:
            c -= fen[k]
            k -= k & -k
        best = -1
        lo, hi = l - 1 + size, r + size
        while lo < hi:
            if lo & 1:
                best = max(best, seg[lo])
                lo += 1
            if hi & 1:
                hi -= 1
                best = max(best, seg[hi])
            lo //= 2
            hi //= 2
        res[j] = (c, best)
    return res


def rand_range(rng: random.Random, n: int) -> tuple[int, int]:
    t = rng.random()
    if t < 0.1:
        l = rng.randint(1, n)
        return l, l
    if t < 0.15:
        return 1, n
    if t < 0.4:
        ln = rng.randint(1, min(n, 64))
        l = rng.randint(1, n - ln + 1)
        return l, l + ln - 1
    l, r = sorted((rng.randint(1, n), rng.randint(1, n)))
    return l, r


def rand_budget(rng: random.Random, a: list[int], l: int, r: int, hi: int) -> int:
    t = rng.random()
    if t < 0.3:
        return a[rng.randint(l, r) - 1]                       # exactly a price in range
    if t < 0.4:
        return max(1, a[rng.randint(l, r) - 1] - 1)           # just below a price
    if t < 0.47:
        return 1                                              # below (almost) everything
    if t < 0.54:
        return hi                                             # above everything
    return rng.randint(1, hi)


def rand_queries(rng: random.Random, a: list[int], q: int, hi: int) -> list[Query]:
    out = []
    for _ in range(q):
        l, r = rand_range(rng, len(a))
        out.append((l, r, rand_budget(rng, a, l, r, hi)))
    return out


def hand() -> Case:
    a = [5, 2, 8, 6, 3, 9, 4, 7, 2, 8]
    n = len(a)
    queries = []
    for l in range(1, n + 1):
        for r in range(l, n + 1):
            for x in (1, 2, 5, 7, 8, 10):
                queries.append((l, r, x))
    return a, queries[:1000]


def single() -> Case:
    return [MAX_A], [(1, 1, MAX_A), (1, 1, MAX_A - 1), (1, 1, 1), (1, 1, MAX_A), (1, 1, MAX_A)]


def rand_case(seed: int, n: int, q: int, hi: int) -> Case:
    rng = random.Random(seed)
    a = [rng.randint(1, hi) for _ in range(n)]
    return a, rand_queries(rng, a, q, hi)


def all_equal(seed: int, n: int, q: int) -> Case:
    rng = random.Random(seed)
    a = [777] * n
    queries = []
    for _ in range(q):
        l, r = rand_range(rng, n)
        queries.append((l, r, rng.choice((776, 777, 778, 1, MAX_A))))
    return a, queries


def mountain(seed: int, n: int, q: int) -> Case:
    """Prices rise to the middle, then fall: every range has its prices <= x
    split into two runs, and the largest one sits next to the budget."""
    rng = random.Random(seed)
    half = n // 2
    a = [1 + 3 * i for i in range(half)] + [1 + 3 * (n - 1 - i) for i in range(half, n)]
    return a, rand_queries(rng, a, q, 3 * n)


def long_ranges(seed: int, n: int, q: int) -> Case:
    rng = random.Random(seed)
    a = [rng.randint(1, MAX_A) for _ in range(n)]
    queries = []
    for _ in range(q):
        l, r = rng.randint(1, n // 3), rng.randint(2 * n // 3, n)
        queries.append((l, r, rand_budget(rng, a, l, r, MAX_A)))
    return a, queries


def zeros_and_full(seed: int, n: int, q: int) -> Case:
    """Alternates budgets below every price (count 0, key 0) with the full
    range at a budget above every price (count N, a key with high bits)."""
    rng = random.Random(seed)
    a = [rng.randint(500, 900) for _ in range(n)]
    queries = []
    for j in range(q):
        if j % 3 == 0:
            queries.append((1, n, 1000))
        elif j % 3 == 1:
            l, r = rand_range(rng, n)
            queries.append((l, r, rng.randint(1, 499)))
        else:
            l, r = rand_range(rng, n)
            queries.append((l, r, rng.randint(400, 1000)))
    return a, queries


def powers_of_two(seed: int, q: int) -> Case:
    rng = random.Random(seed)
    n = (1 << 14) + 1
    a = [rng.randint(1, 5000) for _ in range(n)]
    queries = [(1, n, 2500), (2, n, 5000), (1, 1 << 14, 1), (n, n, a[-1])]
    while len(queries) < q:
        k = rng.randint(0, 14)
        ln = max(1, min(n, (1 << k) + rng.choice((-1, 0, 1))))
        l = rng.randint(1, n - ln + 1)
        queries.append((l, l + ln - 1, rand_budget(rng, a, l, l + ln - 1, 5000)))
    return a, queries


def validate(a: list[int], queries: list[Query], cap_n: int, cap_q: int) -> None:
    n = len(a)
    assert 1 <= n <= min(cap_n, MAX_N) and 1 <= len(queries) <= min(cap_q, MAX_Q)
    assert all(1 <= v <= MAX_A for v in a)
    assert all(1 <= l <= r <= n and 1 <= x <= MAX_A for l, r, x in queries)


def encode(a: list[int], queries: list[Query]) -> list[str]:
    lines = []
    last = 0
    for (l, r, x), (c, _) in zip(queries, answers(a, queries)):
        el, er, ex = l ^ last, r ^ last, x ^ last
        assert 0 <= el < 1 << 30 and 0 <= er < 1 << 30 and 0 <= ex < 1 << 30
        lines.append(f"{el} {er} {ex}")
        last = c
    return lines


def main() -> None:
    out = Path(sys.argv[1])
    cases: list[tuple[Case, int, int]] = []

    # --- subtask 1: N, Q <= 1,000
    cases.append((hand(), 1000, 1000))
    cases.append((single(), 1000, 1000))
    cases.append((rand_case(20261205 + 201, 1000, 1000, 20), 1000, 1000))

    # --- subtask 2: N, Q <= 5,000
    cases.append((rand_case(20261205 + 202, 5000, 5000, MAX_A), 5000, 5000))
    cases.append((all_equal(20261205 + 203, 4000, 4000), 5000, 5000))
    cases.append((mountain(20261205 + 204, 5000, 5000), 5000, 5000))

    # --- subtask 3: full
    cases.append((long_ranges(20261205 + 205, MAX_N, MAX_Q), MAX_N, MAX_Q))  # slow.cpp must TLE here
    cases.append((zeros_and_full(20261205 + 206, 20_000, 12_000), MAX_N, MAX_Q))
    cases.append((powers_of_two(20261205 + 207, 10_000), MAX_N, MAX_Q))
    cases.append((rand_case(20261205 + 208, 20_000, 10_000, 100), MAX_N, MAX_Q))

    assert len(cases) == 10
    for index, ((a, queries), cap_n, cap_q) in enumerate(cases, start=1):
        validate(a, queries, cap_n, cap_q)
        lines = [f"{len(a)} {len(queries)}", " ".join(map(str, a))] + encode(a, queries)
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
