#!/usr/bin/env python3
"""Testcase generator for lp_mo01_expiry_patrol (Expiry Patrol).

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N, Q <= 1,000; cases 4-6 N, Q <= 10^4; cases 7-10 N, Q <= 5*10^4.
Days are 1..10^9. A patrol (l, r, t) checks slot j on day t + (j - l) and
counts d_j < t + j - l. Covers N = 1, a carton checked exactly on its expiry
day (not counted) and one day after (counted), t so small that nothing is
expired and so large that everything is, diagonal shelves d_j = j + c (many
equal d_j - j inside a block, so a restock must remove exactly one copy of
the old value), restocking a slot with the day it already has, l = r, the
full range, ranges inside one block and ranges that start or end on a block
boundary of several block sizes (64, 256, 400, 512, 1024), and restock-heavy
runs. Every case has at least one patrol.
Case 7 (the largest) has N = Q = 5*10^4 and only patrols of long ranges: the
check-every-slot slow.cpp needs about 2 * 10^9 steps and must time out.
Testcases must fit the harness's 6 MiB budget, so only case 7 is full size.
"""

import random
import sys
from pathlib import Path

MAX_N = 50_000
MAX_Q = 50_000
MAX_D = 10**9
BOUNDARIES = (64, 256, 400, 512, 1024)

Op = tuple[int, ...]
Case = tuple[list[int], list[Op]]


def rand_range(rng: random.Random, n: int) -> tuple[int, int]:
    t = rng.random()
    if t < 0.05:
        l = rng.randint(1, n)
        return l, l
    if t < 0.08:
        return 1, n
    if t < 0.25:                                  # start or end on a block edge
        b = rng.choice(BOUNDARIES)
        edge = rng.randint(0, n // b) * b
        l = min(n, edge + rng.choice((0, 1)))
        l = max(1, l)
        return l, rng.randint(l, n)
    if t < 0.4:
        ln = rng.randint(1, min(n, 80))           # short range
        l = rng.randint(1, n - ln + 1)
        return l, l + ln - 1
    l, r = sorted((rng.randint(1, n), rng.randint(1, n)))
    return l, r


def ops(rng: random.Random, d: list[int], q: int, p_update: float, day) -> list[Op]:
    n = len(d)
    out: list[Op] = []
    for _ in range(q):
        if rng.random() < p_update:
            i = rng.randint(1, n)
            x = d[i - 1] if rng.random() < 0.1 else day()   # sometimes the same day
            d[i - 1] = x
            out.append((1, i, x))
        else:
            l, r = rand_range(rng, n)
            if rng.random() < 0.4:                  # some slot checked on its expiry day (+0) or the day after (+1)
                j = rng.randint(l, r)
                t = d[j - 1] - (j - l) + rng.choice((0, 1))
                t = max(1, min(MAX_D, t))
            else:
                t = day()
            out.append((2, l, r, t))
    if all(o[0] == 1 for o in out):
        out[-1] = (2, 1, n, day())
    return out


def hand() -> Case:
    d = [5, 3, 9, 3, 7, 1, 8, 4, 3, 6]
    out: list[Op] = []
    n = len(d)
    for l in range(1, n + 1):
        for r in range(l, n + 1):
            out.append((2, l, r, 3 + (l + r) % 5))
    out += [(1, 4, 10), (1, 2, 3), (1, 9, 1), (2, 1, 10, 3), (2, 1, 10, 1), (2, 1, 10, 10)]
    return d, out


def single() -> Case:
    return [7], [(2, 1, 1, 7), (2, 1, 1, 8), (1, 1, 5), (2, 1, 1, 6), (1, 1, MAX_D), (2, 1, 1, MAX_D), (2, 1, 1, 1)]


def rand_case(seed: int, n: int, q: int, p_update: float, hi: int) -> Case:
    rng = random.Random(seed)
    day = lambda: rng.randint(1, hi)
    d = [day() for _ in range(n)]
    return d[:], ops(rng, d, q, p_update, day)


def long_checks(seed: int, n: int, q: int) -> Case:
    """Only patrols, almost all spanning 80%+ of the shelf: slow.cpp walks
    about n * q * 0.85 slots."""
    rng = random.Random(seed)
    d = [rng.randint(1, MAX_D) for _ in range(n)]
    out: list[Op] = []
    for _ in range(q):
        l = rng.randint(1, n // 10)
        r = rng.randint(n - n // 10, n)
        out.append((2, l, r, rng.randint(1, MAX_D)))
    return d, out


def few_days(seed: int, n: int, q: int, p_update: float) -> Case:
    """Days from a set of 5: many equal days in every block."""
    rng = random.Random(seed)
    day = lambda: rng.choice((1, 2, 3, 500_000_000, MAX_D))
    d = [day() for _ in range(n)]
    return d[:], ops(rng, d, q, p_update, day)


def extremes(seed: int, n: int, q: int) -> Case:
    """Days in [10^5, 10^9 - 10^5]: t = 1 finds nothing (the last check day is
    at most n < 10^5), t = 10^9 finds every carton (answer r - l + 1)."""
    rng = random.Random(seed)
    lo, hi = 100_000, MAX_D - 100_000
    d = [rng.randint(lo, hi) for _ in range(n)]
    out: list[Op] = []
    for j in range(q):
        if j % 4 == 3:
            i = rng.randint(1, n)
            x = rng.randint(lo, hi)
            d[i - 1] = x
            out.append((1, i, x))
        else:
            l, r = rand_range(rng, n)
            out.append((2, l, r, rng.choice((1, 2, MAX_D, MAX_D - 1))))
    return d, out


def diagonal(seed: int, n: int, q: int, p_update: float) -> Case:
    """Mostly d_j = j + c: d_j - j is the same value c many times in every
    block (a restock must remove one copy), and a patrol with t = c + l + s
    finds every such carton when s = 1 and none when s = 0."""
    rng = random.Random(seed)
    c = 1000
    noisy = lambda i: i + c if rng.random() < 0.8 else rng.randint(1, 3 * n)
    d = [noisy(i) for i in range(1, n + 1)]
    start = d[:]
    out: list[Op] = []
    for _ in range(q):
        if rng.random() < p_update:
            i = rng.randint(1, n)
            x = noisy(i)
            d[i - 1] = x
            out.append((1, i, x))
        else:
            l, r = rand_range(rng, n)
            out.append((2, l, r, c + l + rng.choice((-1, 0, 0, 1, 1, 2))))
    if all(o[0] == 1 for o in out):
        out[-1] = (2, 1, n, c + 2)
    return start, out


def validate(case: Case, cap: int) -> None:
    d, out = case
    n = len(d)
    assert 1 <= n <= min(cap, MAX_N) and 1 <= len(out) <= min(cap, MAX_Q)
    assert all(1 <= x <= MAX_D for x in d)
    assert any(o[0] == 2 for o in out)
    for o in out:
        if o[0] == 1:
            assert len(o) == 3 and 1 <= o[1] <= n and 1 <= o[2] <= MAX_D
        else:
            assert len(o) == 4 and 1 <= o[1] <= o[2] <= n and 1 <= o[3] <= MAX_D  # t


def main() -> None:
    out = Path(sys.argv[1])
    seed = 20261205 + 400
    cases: list[tuple[Case, int]] = []

    # --- subtask 1: N, Q <= 1,000
    cases.append((hand(), 1000))
    cases.append((single(), 1000))
    cases.append((few_days(seed + 1, 1000, 1000, 0.4), 1000))

    # --- subtask 2: N, Q <= 10^4
    cases.append((rand_case(seed + 2, 10_000, 10_000, 0.3, MAX_D), 10_000))
    cases.append((diagonal(seed + 3, 10_000, 10_000, 0.6), 10_000))
    cases.append((extremes(seed + 4, 10_000, 10_000), 10_000))

    # --- subtask 3: full
    cases.append((long_checks(seed + 5, MAX_N, MAX_Q), MAX_N))  # slow.cpp must TLE here
    cases.append((rand_case(seed + 6, MAX_N, 20_000, 0.5, 1000), MAX_N))
    cases.append((diagonal(seed + 7, 30_000, 20_000, 0.5), MAX_N))
    cases.append((rand_case(seed + 8, 40_000, 15_000, 0.2, MAX_D), MAX_N))

    assert len(cases) == 10
    for index, ((d, ops_), cap) in enumerate(cases, start=1):
        validate((d, ops_), cap)
        lines = [f"{len(d)} {len(ops_)}", " ".join(map(str, d))]
        lines += [" ".join(map(str, o)) for o in ops_]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
