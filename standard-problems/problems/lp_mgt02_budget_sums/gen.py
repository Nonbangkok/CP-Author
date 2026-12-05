#!/usr/bin/env python3
"""Testcase generator for lp_mgt02_budget_sums (Budget Sums).

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N, Q <= 1,000; cases 4-6 N, Q <= 5,000; cases 7-10 N, Q <= 10^5.
Requests and caps are 1..10^9. The generator first picks every decoded plan
(l, r, x), then answers all of them itself (offline, by increasing x, with
two Fenwick trees: how many requests <= x and their sum; a different method
from solution.cpp, so the two check each other), and only then writes plan j
encoded with key = (total of plan j - 1) mod 10^6 (0 before the first plan).
A solution that sorts or reorders the plans cannot decode them.
Covers N = 1, caps equal to a request (paid in full), one below it (capped),
caps below every request (total = x * length), caps above every request
(total = plain range sum), all requests equal, a mountain-shaped row, l = r,
the full range, ranges of length 2^k - 1, 2^k, 2^k + 1, and totals far past
2^31 (above 6 * 10^13 in case 7, and 10^9 * length when every request is near
10^9 in case 8), so 32-bit sums or a 32-bit x * count fail.
Case 7 (the largest) has N = Q = 10^5 and long ranges: the add-every-office
slow.cpp needs about 6 * 10^9 steps and must time out.
Testcases must fit the harness's 6 MiB budget, so only case 7 is full size.
"""

import random
import sys
from pathlib import Path

MAX_N = 100_000
MAX_Q = 100_000
MAX_A = 10**9
KEY_MOD = 10**6

Plan = tuple[int, int, int]
Case = tuple[list[int], list[Plan]]


def answers(a: list[int], plans: list[Plan]) -> list[int]:
    """sum of min(a_j, x) over [l, r] for every plan, offline."""
    n = len(a)
    fen_cnt = [0] * (n + 1)
    fen_sum = [0] * (n + 1)
    by_value = sorted(range(n), key=lambda i: a[i])
    order = sorted(range(len(plans)), key=lambda j: plans[j][2])
    res = [0] * len(plans)
    p = 0
    for j in order:
        l, r, x = plans[j]
        while p < n and a[by_value[p]] <= x:
            i = by_value[p]
            k = i + 1
            while k <= n:
                fen_cnt[k] += 1
                fen_sum[k] += a[i]
                k += k & -k
            p += 1
        c = s = 0
        k = r
        while k > 0:
            c += fen_cnt[k]
            s += fen_sum[k]
            k -= k & -k
        k = l - 1
        while k > 0:
            c -= fen_cnt[k]
            s -= fen_sum[k]
            k -= k & -k
        res[j] = s + x * (r - l + 1 - c)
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


def rand_cap(rng: random.Random, a: list[int], l: int, r: int, hi: int) -> int:
    t = rng.random()
    if t < 0.3:
        return a[rng.randint(l, r) - 1]                       # exactly a request in range
    if t < 0.4:
        return max(1, a[rng.randint(l, r) - 1] - 1)           # just below a request
    if t < 0.47:
        return 1                                              # below (almost) everything
    if t < 0.54:
        return hi                                             # above everything
    return rng.randint(1, hi)


def rand_plans(rng: random.Random, a: list[int], q: int, hi: int) -> list[Plan]:
    out = []
    for _ in range(q):
        l, r = rand_range(rng, len(a))
        out.append((l, r, rand_cap(rng, a, l, r, hi)))
    return out


def hand() -> Case:
    a = [4, 10, 7, 1, 12, 5, 7, 3, 10, 6]
    n = len(a)
    plans = []
    for l in range(1, n + 1):
        for r in range(l, n + 1):
            for x in (1, 4, 6, 7, 11, 13):
                plans.append((l, r, x))
    return a, plans


def single() -> Case:
    return [MAX_A], [(1, 1, MAX_A), (1, 1, MAX_A - 1), (1, 1, 1), (1, 1, MAX_A), (1, 1, 2)]


def rand_case(seed: int, n: int, q: int, hi: int) -> Case:
    rng = random.Random(seed)
    a = [rng.randint(1, hi) for _ in range(n)]
    return a, rand_plans(rng, a, q, hi)


def all_equal(seed: int, n: int, q: int) -> Case:
    rng = random.Random(seed)
    a = [777] * n
    plans = []
    for _ in range(q):
        l, r = rand_range(rng, n)
        plans.append((l, r, rng.choice((776, 777, 778, 1, MAX_A))))
    return a, plans


def mountain(seed: int, n: int, q: int) -> Case:
    """Requests rise to the middle, then fall: the requests above the cap form
    one block in the middle of the row."""
    rng = random.Random(seed)
    half = n // 2
    a = [1 + 3 * i for i in range(half)] + [1 + 3 * (n - 1 - i) for i in range(half, n)]
    return a, rand_plans(rng, a, q, 3 * n)


def long_ranges(seed: int, n: int, q: int) -> Case:
    rng = random.Random(seed)
    a = [rng.randint(MAX_A // 2, MAX_A) if rng.random() < 0.5 else rng.randint(1, MAX_A) for _ in range(n)]
    plans = []
    for _ in range(q):
        l, r = rng.randint(1, n // 3), rng.randint(2 * n // 3, n)
        plans.append((l, r, rand_cap(rng, a, l, r, MAX_A)))
    return a, plans


def huge_totals(seed: int, n: int, q: int) -> Case:
    """Requests near 10^9 and caps near 10^9: totals near 10^9 * length."""
    rng = random.Random(seed)
    a = [rng.randint(MAX_A - 1000, MAX_A) for _ in range(n)]
    plans = []
    for _ in range(q):
        l, r = rand_range(rng, n)
        plans.append((l, r, rng.choice((MAX_A, MAX_A - 500, a[rng.randint(l, r) - 1], 1))))
    return a, plans


def powers_of_two(seed: int, q: int) -> Case:
    rng = random.Random(seed)
    n = (1 << 14) + 1
    a = [rng.randint(1, 5000) for _ in range(n)]
    plans = [(1, n, 2500), (2, n, 5000), (1, 1 << 14, 1), (n, n, a[-1])]
    while len(plans) < q:
        k = rng.randint(0, 14)
        ln = max(1, min(n, (1 << k) + rng.choice((-1, 0, 1))))
        l = rng.randint(1, n - ln + 1)
        plans.append((l, l + ln - 1, rand_cap(rng, a, l, l + ln - 1, 5000)))
    return a, plans


def validate(a: list[int], plans: list[Plan], cap_n: int, cap_q: int) -> None:
    n = len(a)
    assert 1 <= n <= min(cap_n, MAX_N) and 1 <= len(plans) <= min(cap_q, MAX_Q)
    assert all(1 <= v <= MAX_A for v in a)
    assert all(1 <= l <= r <= n and 1 <= x <= MAX_A for l, r, x in plans)


def encode(a: list[int], plans: list[Plan]) -> list[str]:
    lines = []
    key = 0
    for (l, r, x), total in zip(plans, answers(a, plans)):
        el, er, ex = l ^ key, r ^ key, x ^ key
        assert 0 <= el < 1 << 30 and 0 <= er < 1 << 30 and 0 <= ex < 1 << 30
        lines.append(f"{el} {er} {ex}")
        key = total % KEY_MOD
    return lines


def main() -> None:
    out = Path(sys.argv[1])
    cases: list[tuple[Case, int, int]] = []

    # --- subtask 1: N, Q <= 1,000
    cases.append((hand(), 1000, 1000))
    cases.append((single(), 1000, 1000))
    cases.append((rand_case(20261205 + 301, 1000, 1000, 20), 1000, 1000))

    # --- subtask 2: N, Q <= 5,000
    cases.append((rand_case(20261205 + 302, 5000, 5000, MAX_A), 5000, 5000))
    cases.append((all_equal(20261205 + 303, 4000, 4000), 5000, 5000))
    cases.append((mountain(20261205 + 304, 5000, 5000), 5000, 5000))

    # --- subtask 3: full
    cases.append((long_ranges(20261205 + 305, MAX_N, MAX_Q), MAX_N, MAX_Q))  # slow.cpp must TLE here
    cases.append((huge_totals(20261205 + 306, 12_000, 6_000), MAX_N, MAX_Q))
    cases.append((powers_of_two(20261205 + 307, 10_000), MAX_N, MAX_Q))
    cases.append((rand_case(20261205 + 308, 12_000, 8_000, 100), MAX_N, MAX_Q))

    assert len(cases) == 10
    for index, ((a, plans), cap_n, cap_q) in enumerate(cases, start=1):
        validate(a, plans, cap_n, cap_q)
        lines = [f"{len(a)} {len(plans)}", " ".join(map(str, a))] + encode(a, plans)
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
