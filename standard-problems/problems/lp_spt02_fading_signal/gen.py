#!/usr/bin/env python3
"""Testcase generator for lp_spt02_fading_signal (Fading Signal).

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N, Q <= 1,000; cases 4-6 N, Q <= 5,000; cases 7-10 N, Q <= 10^5.

Thresholds k are not random guesses: a right-to-left sweep keeps, for every
start l, the distinct values of gcd(a_l .. a_r) with the first r reaching each
(at most ~30 of them), and k is picked from that list: exactly a value
(answer = where it first appears), just below the previous value, inside a
gap, below the last value (answer -1), or at least a_l (answer l). Arrays:
"dips" (products of 2^8 3^4 5^2 7 11 13 where each prime's exponent drops at
its own rare rate, so the gcd fades in many small steps over long stretches;
in "dips-slow" 7 and 11 never drop before the last station, which is a multiple
of 7 but not of 11, so k < 7 runs to the end (-1) and 7 <= k < 77 answers
exactly N, often from far away),
blocks sharing a big factor, plain random values (the gcd falls to 1 fast),
all equal values, sprinkled 1s, N = 1, values and k at 10^9.
Case 7 (the largest) is "dips" with N = Q = 10^5 and most answers far away
or -1: the one-station-at-a-time slow.cpp needs billions of gcd steps there
and must time out. Testcases must fit the harness's 6 MiB budget, so only
case 7 is full size.
"""

import random
import sys
from math import gcd
from pathlib import Path

MAX_N = 100_000
MAX_Q = 100_000
MAX_V = 10**9

PRIMES = [(2, 8), (3, 4), (5, 2), (7, 1), (11, 1), (13, 1)]  # full product 518,918,400


def dips(rng: random.Random, n: int, rates: list[float]) -> list[int]:
    a = []
    for _ in range(n):
        x = 1
        for (p, e), rate in zip(PRIMES, rates):
            x *= p ** (e if rng.random() >= rate else rng.randint(0, e - 1))
        a.append(x)
    return a


def blocks(rng: random.Random, n: int, lo: int, hi: int) -> list[int]:
    a: list[int] = []
    while len(a) < n:
        base = rng.randint(1000, 10**6)
        a += [base * rng.randint(1, MAX_V // base) for _ in range(rng.randint(lo, hi))]
    return a[:n]


def sprinkled_ones(rng: random.Random, n: int) -> list[int]:
    g = rng.choice([6, 30, 210, 2310])
    return [1 if rng.random() < 0.002 else g * rng.randint(1, 1000) for _ in range(n)]


def breakpoints_queries(rng: random.Random, a: list[int], q: int, mix: dict[str, float]) -> list[tuple[int, int]]:
    """Pick q starts, then sweep l = n..1 keeping [(gcd value, first r)] for
    the prefixes of a[l..], and choose k for each start from that list."""
    n = len(a)
    early = mix.get("early", 0.0)
    starts: dict[int, list[int]] = {}
    for j in range(q):
        l = rng.randint(1, max(1, n // 4)) if rng.random() < early else rng.randint(1, n)
        starts.setdefault(l, []).append(j)
    modes = sorted(mix.keys() - {"early"})
    weights = [mix[m] for m in modes]
    queries: list[tuple[int, int]] = [(0, 0)] * q
    cur: list[tuple[int, int]] = []          # for start l+1
    for l in range(n, 0, -1):
        x = a[l - 1]
        nxt = [(x, l)]
        for g, r in cur:
            h = gcd(x, g)
            if h != nxt[-1][0]:
                nxt.append((h, r))
        cur = nxt
        for j in starts.get(l, ()):
            mode = rng.choices(modes, weights)[0]
            last = cur[-1][0]
            if mode == "none" and last == 1:
                mode = "far"                                                # no k below 1
            if mode == "none" and last > 1:
                k = rng.randint(max(1, last - 3), last - 1) if rng.random() < 0.5 else rng.randint(1, last - 1)
            elif mode == "far" and len(cur) > 1:
                i = len(cur) - 1 - rng.randint(0, min(2, len(cur) - 2))     # one of the last values
                k = cur[i][0] if rng.random() < 0.5 else cur[i - 1][0] - 1
            elif mode == "exact":
                k = rng.choice(cur)[0]
            elif mode == "gap" and len(cur) > 1:
                i = rng.randint(1, len(cur) - 1)
                k = rng.randint(cur[i][0], cur[i - 1][0] - 1)
            elif mode == "self":
                k = rng.randint(x, max(x, min(MAX_V, 2 * x)))
            else:
                k = rng.randint(1, MAX_V)
            queries[j] = (l, k)
    return queries


def make(seed: int, kind: str, n: int, q: int, mix: dict[str, float]) -> tuple[list[int], list[tuple[int, int]]]:
    rng = random.Random(seed)
    if kind == "dips-slow":
        a = dips(rng, n, [0.0004, 0.0007, 0.0002, 0.0, 0.0, 0.0001])     # 7 * 11 divides every value
        a[-1] = 7 * 2 ** rng.randint(0, 8)                               # ... but the last: 7 <= k < 77 answers N
    elif kind == "dips":
        a = dips(rng, n, [0.01, 0.03, 0.005, 0.002, 0.008, 0.004])
    elif kind == "blocks":
        a = blocks(rng, n, 1, max(2, n // 20))
    elif kind == "random":
        a = [rng.randint(1, MAX_V) for _ in range(n)]
    elif kind == "equal":
        a = [MAX_V] * n
    elif kind == "ones":
        a = sprinkled_ones(rng, n)
    else:
        raise ValueError(kind)
    return a, breakpoints_queries(rng, a, q, mix)


def hand() -> tuple[list[int], list[tuple[int, int]]]:
    a = [24, 36, 60, 90, 45, 7, 14, 28, 1, 5]
    n = len(a)
    ks = [1, 2, 4, 5, 6, 7, 11, 12, 13, 14, 15, 23, 24, 30, 44, 45, 59, 60, 89, 90, MAX_V]
    return a, [(l, k) for l in range(1, n + 1) for k in ks]


def single() -> tuple[list[int], list[tuple[int, int]]]:
    return [MAX_V], [(1, 1), (1, MAX_V - 1), (1, MAX_V)]


def validate(a: list[int], queries: list[tuple[int, int]], cap_n: int, cap_q: int) -> None:
    n = len(a)
    assert 1 <= n <= min(cap_n, MAX_N) and 1 <= len(queries) <= min(cap_q, MAX_Q)
    assert all(1 <= x <= MAX_V for x in a)
    assert all(1 <= l <= n and 1 <= k <= MAX_V for l, k in queries)


MIX_ALL = {"none": 0.15, "far": 0.2, "exact": 0.2, "gap": 0.25, "self": 0.1, "rand": 0.1}
MIX_SLOW = {"early": 0.6, "none": 0.45, "far": 0.35, "exact": 0.05, "gap": 0.1, "self": 0.03, "rand": 0.02}


def main() -> None:
    out = Path(sys.argv[1])
    cases = []

    # --- subtask 1: N, Q <= 1,000
    cases.append((hand(), 1000, 1000))
    cases.append((single(), 1000, 1000))
    cases.append((make(20261205 + 201, "dips", 1000, 1000, MIX_ALL), 1000, 1000))

    # --- subtask 2: N, Q <= 5,000
    cases.append((make(20261205 + 202, "dips-slow", 5000, 5000, MIX_SLOW), 5000, 5000))
    cases.append((make(20261205 + 203, "blocks", 5000, 5000, MIX_ALL), 5000, 5000))
    cases.append((make(20261205 + 204, "equal", 5000, 5000, MIX_ALL), 5000, 5000))

    # --- subtask 3: full
    cases.append((make(20261205 + 205, "dips-slow", MAX_N, MAX_Q, MIX_SLOW), MAX_N, MAX_Q))  # slow.cpp must TLE here
    cases.append((make(20261205 + 206, "blocks", 40_000, 10_000, MIX_ALL), MAX_N, MAX_Q))
    cases.append((make(20261205 + 207, "ones", 30_000, 10_000, MIX_ALL), MAX_N, MAX_Q))
    cases.append((make(20261205 + 208, "random", 20_000, 10_000, MIX_ALL), MAX_N, MAX_Q))

    assert len(cases) == 10
    for index, ((a, queries), cap_n, cap_q) in enumerate(cases, start=1):
        validate(a, queries, cap_n, cap_q)
        lines = [f"{len(a)} {len(queries)}", " ".join(map(str, a))]
        lines += [f"{l} {k}" for l, k in queries]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
