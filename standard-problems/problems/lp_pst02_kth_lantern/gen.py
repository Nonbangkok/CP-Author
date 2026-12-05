#!/usr/bin/env python3
"""Testcase generator for lp_pst02_kth_lantern (K-th Lantern).

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N, Q <= 1,000; cases 4-6 N, Q <= 5,000; cases 7-10 N <= 10^5,
Q <= 5 * 10^4. Brightness is 1..10^9. The generator first picks every decoded
query (l1, r1, l2, r2, k), then answers all of them itself with a WAVELET
MATRIX over the compressed values (a different structure from solution.cpp's
persistent tree, so the two check each other; both stretches are walked
down the same levels together), and only then writes query j encoded with
z = (answer of query j - 1) mod 10^6 (0 before the first). A solution that
reads ahead cannot decode anything.
Covers N = 1, k = 1, k = the whole combined count, k at the seam between
the two stretches, identical stretches (every lantern counted twice), nested
and overlapping stretches, disjoint ones in either order, l = r, the full
row, all brightness equal, many repeats (small values), sorted rows (rising
and falling), stretch lengths 2^k - 1, 2^k, 2^k + 1, and answers above 10^6
(so the key really is a remainder).
Case 7 (the largest) has N = 10^5, Q = 5 * 10^4 and long stretches: the
copy-and-nth_element slow.cpp needs about 5 * 10^9 steps and must time out.
Testcases must fit the harness's 6 MiB budget, so only case 7 is full size.
"""

import random
import sys
from pathlib import Path

MAX_N = 100_000
MAX_Q = 50_000
MAX_A = 10**9
KEY_MOD = 10**6
ENC_LIMIT = 1 << 20  # every encoded number is < 2^20

Query = tuple[int, int, int, int, int]  # l1, r1, l2, r2, k (decoded)
Case = tuple[list[int], list[Query]]


def answers(a: list[int], queries: list[Query]) -> list[int]:
    """k-th smallest of a[l1..r1] + a[l2..r2] for every query (wavelet matrix)."""
    n = len(a)
    vals = sorted(set(a))
    rank = {v: i for i, v in enumerate(vals)}
    cur = [rank[v] for v in a]
    bits = max(1, (len(vals) - 1).bit_length())
    levels = []  # (bit, zeros among cur[0:i] for every i, zeros in all)
    for b in range(bits - 1, -1, -1):
        pref = [0] * (n + 1)
        zeros, ones = [], []
        c = 0
        for idx, x in enumerate(cur):
            if (x >> b) & 1:
                ones.append(x)
            else:
                zeros.append(x)
                c += 1
            pref[idx + 1] = c
        levels.append((b, pref, c))
        cur = zeros + ones
    res = []
    for l1, r1, l2, r2, k in queries:
        lo1, hi1, lo2, hi2 = l1 - 1, r1, l2 - 1, r2
        val = 0
        for b, pref, total_zeros in levels:
            z = pref[hi1] - pref[lo1] + pref[hi2] - pref[lo2]
            if k <= z:
                lo1, hi1, lo2, hi2 = pref[lo1], pref[hi1], pref[lo2], pref[hi2]
            else:
                k -= z
                val |= 1 << b
                lo1 = total_zeros + lo1 - pref[lo1]
                hi1 = total_zeros + hi1 - pref[hi1]
                lo2 = total_zeros + lo2 - pref[lo2]
                hi2 = total_zeros + hi2 - pref[hi2]
        res.append(vals[val])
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


def rand_pair(rng: random.Random, n: int) -> tuple[int, int, int, int]:
    t = rng.random()
    l1, r1 = rand_range(rng, n)
    if t < 0.15:
        return l1, r1, l1, r1                                  # identical
    if t < 0.3:
        l2 = rng.randint(l1, r1)
        return l1, r1, l2, rng.randint(l2, r1)                 # nested
    if t < 0.45 and r1 < n:
        return l1, r1, r1 + 1, rng.randint(r1 + 1, n)          # touching, second after
    l2, r2 = rand_range(rng, n)
    return l1, r1, l2, r2


def rand_k(rng: random.Random, len1: int, len2: int) -> int:
    total = len1 + len2
    return rng.choice((1, total, len1, min(total, len1 + 1), (total + 1) // 2,
                       rng.randint(1, total), rng.randint(1, total)))


def rand_queries(rng: random.Random, n: int, q: int) -> list[Query]:
    out = []
    for _ in range(q):
        l1, r1, l2, r2 = rand_pair(rng, n)
        out.append((l1, r1, l2, r2, rand_k(rng, r1 - l1 + 1, r2 - l2 + 1)))
    return out


def hand() -> Case:
    a = [5, 1, 4, 4, 9, 2, 4, 7]
    rng = random.Random(20261205 + 501)
    return a, rand_queries(rng, len(a), 1000)


def single() -> Case:
    return [MAX_A], [(1, 1, 1, 1, 1), (1, 1, 1, 1, 2), (1, 1, 1, 1, 2)]


def rand_case(seed: int, n: int, q: int, hi: int) -> Case:
    rng = random.Random(seed)
    a = [rng.randint(1, hi) for _ in range(n)]
    return a, rand_queries(rng, n, q)


def all_equal(seed: int, n: int, q: int) -> Case:
    rng = random.Random(seed)
    return [123_456_789] * n, rand_queries(rng, n, q)


def overlap_heavy(seed: int, n: int, q: int) -> Case:
    """Every query's stretches overlap or nest; values repeat a lot."""
    rng = random.Random(seed)
    a = [rng.randint(1, 40) * 25_000_000 for _ in range(n)]
    out = []
    for _ in range(q):
        l1, r1 = sorted((rng.randint(1, n), rng.randint(1, n)))
        l2 = rng.randint(max(1, l1 - 50), r1)
        r2 = rng.randint(max(l2, l1), n)
        out.append((l1, r1, l2, r2, rand_k(rng, r1 - l1 + 1, r2 - l2 + 1)))
    return a, out


def long_ranges(seed: int, n: int, q: int) -> Case:
    rng = random.Random(seed)
    a = [rng.randint(1, MAX_A) for _ in range(n)]
    out = []
    for _ in range(q):
        l1, r1 = rng.randint(1, n // 4), rng.randint(3 * n // 4, n)
        l2, r2 = rng.randint(1, n // 4), rng.randint(3 * n // 4, n)
        out.append((l1, r1, l2, r2, rand_k(rng, r1 - l1 + 1, r2 - l2 + 1)))
    return a, out


def disjoint_far(seed: int, n: int, q: int) -> Case:
    """The two stretches never meet; the second is often the earlier one."""
    rng = random.Random(seed)
    a = [rng.randint(1, MAX_A) for _ in range(n)]
    out = []
    for _ in range(q):
        cut = rng.randint(1, n - 1)
        x = sorted((rng.randint(1, cut), rng.randint(1, cut)))
        y = sorted((rng.randint(cut + 1, n), rng.randint(cut + 1, n)))
        first, second = (x, y) if rng.random() < 0.5 else (y, x)
        l1, r1 = first
        l2, r2 = second
        out.append((l1, r1, l2, r2, rand_k(rng, r1 - l1 + 1, r2 - l2 + 1)))
    return a, out


def powers_of_two(seed: int, q: int) -> Case:
    rng = random.Random(seed)
    n = (1 << 13) + 1
    a = [rng.randint(1, 5000) * 199_999 for _ in range(n)]
    out = [(1, n, 1, n, 1), (1, n, 1, n, 2 * n), (2, n, 1, 1, n), (1, 1 << 13, n, n, 1 << 13)]
    while len(out) < q:
        spans = []
        for _ in range(2):
            k = rng.randint(0, 13)
            ln = max(1, min(n, (1 << k) + rng.choice((-1, 0, 1))))
            l = rng.randint(1, n - ln + 1)
            spans.append((l, l + ln - 1))
        (l1, r1), (l2, r2) = spans
        out.append((l1, r1, l2, r2, rand_k(rng, r1 - l1 + 1, r2 - l2 + 1)))
    return a, out


def sorted_rows(seed: int, n: int, q: int) -> Case:
    """First half rising, second half falling, all distinct."""
    rng = random.Random(seed)
    vals = sorted(rng.sample(range(1, MAX_A + 1), n))
    a = vals[: n // 2] + sorted(vals[n // 2:], reverse=True)
    return a, rand_queries(rng, n, q)


def validate(a: list[int], queries: list[Query], cap_n: int, cap_q: int) -> None:
    n = len(a)
    assert 1 <= n <= min(cap_n, MAX_N) and 1 <= len(queries) <= min(cap_q, MAX_Q)
    assert all(1 <= v <= MAX_A for v in a)
    for l1, r1, l2, r2, k in queries:
        assert 1 <= l1 <= r1 <= n and 1 <= l2 <= r2 <= n
        assert 1 <= k <= (r1 - l1 + 1) + (r2 - l2 + 1)


def encode(a: list[int], queries: list[Query]) -> list[str]:
    lines = []
    z = 0
    for query, ans in zip(queries, answers(a, queries)):
        enc = [x ^ z for x in query]
        assert all(0 <= e < ENC_LIMIT for e in enc)
        lines.append(" ".join(map(str, enc)))
        z = ans % KEY_MOD
    return lines


def main() -> None:
    out = Path(sys.argv[1])
    cases: list[tuple[Case, int, int]] = []

    # --- subtask 1: N, Q <= 1,000
    cases.append((hand(), 1000, 1000))
    cases.append((single(), 1000, 1000))
    cases.append((rand_case(20261205 + 502, 1000, 1000, 5), 1000, 1000))

    # --- subtask 2: N, Q <= 5,000
    cases.append((rand_case(20261205 + 503, 5000, 5000, MAX_A), 5000, 5000))
    cases.append((all_equal(20261205 + 504, 4000, 4000), 5000, 5000))
    cases.append((overlap_heavy(20261205 + 505, 5000, 5000), 5000, 5000))

    # --- subtask 3: full
    cases.append((long_ranges(20261205 + 506, MAX_N, MAX_Q), MAX_N, MAX_Q))  # slow.cpp must TLE here
    cases.append((disjoint_far(20261205 + 507, 15_000, 8_000), MAX_N, MAX_Q))
    cases.append((powers_of_two(20261205 + 508, 6_000), MAX_N, MAX_Q))
    cases.append((sorted_rows(20261205 + 509, 15_000, 8_000), MAX_N, MAX_Q))

    assert len(cases) == 10
    for index, ((a, queries), cap_n, cap_q) in enumerate(cases, start=1):
        validate(a, queries, cap_n, cap_q)
        lines = [f"{len(a)} {len(queries)}", " ".join(map(str, a))] + encode(a, queries)
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
