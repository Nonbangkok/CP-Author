#!/usr/bin/env python3
"""Testcase generator for lp_ter02_rain_level.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N <= 100; cases 4-6 N <= 5,000; cases 7-10 N up to 10^5.

The statement promises that the exact level L is at least 10^-6 away from every
rounding boundary (k + 0.5) / 1000, so that any answer within 10^-6 of L prints
the same three decimals. This file checks that promise exactly: water(x) is
evaluated with fractions.Fraction (no floating point at all), L > x exactly
when water(x) < V, and a case whose L lies within 10^-6 of a boundary has its V
moved by one unit and is checked again. main() also asserts every promise of the
statement (bounds, L <= 2 * 10^9).

What the cases cover: a single trench (case 1, and case 6 where L = 2 * 10^9
exactly, the top of the search range); many dry trenches, so forgetting the
max(0, .) squares a negative depth into a positive volume (most cases); an
integer level (case 4, every answer ends in .000 and truncating a value just
below it prints .999); V = 1 (case 5); V = 10^18 (cases 3, 6, 8); 10^5 equal
trenches, where a naive float sum adds the same term 10^5 times (cases 7, 8);
levels near 10^9 where a "while (hi - lo > 1e-9)" loop never ends (cases 3, 6,
7, 9).
"""

import random
import sys
from bisect import bisect_left
from fractions import Fraction
from math import isqrt
from pathlib import Path

H_MAX = 10**9
W_MAX = 10**4
V_MAX = 10**18
MARGIN = Fraction(1, 10**6)


class Trenches:
    def __init__(self, trenches):
        trenches = sorted(trenches)
        self.heights = [h for h, _ in trenches]
        self.pw, self.pwh, self.pwhh = [0], [0], [0]
        for h, w in trenches:
            self.pw.append(self.pw[-1] + w)
            self.pwh.append(self.pwh[-1] + w * h)
            self.pwhh.append(self.pwhh[-1] + w * h * h)

    def water(self, x: Fraction) -> Fraction:
        """Exact total water when the surface is at level x."""
        k = bisect_left(self.heights, x)  # trenches with h < x
        return x * x * self.pw[k] - 2 * x * self.pwh[k] + self.pwhh[k]


def rounded_level(t: Trenches, volume: int):
    """The exact level rounded to 3 decimals as an integer m (L ~ m / 1000), or
    None when L is within 10^-6 of a rounding boundary."""
    lo, hi = -1, 2 * 10**12 + 1  # water((lo + 1/2) / 1000) < V <= water((hi + 1/2) / 1000)
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if t.water(Fraction(2 * mid + 1, 2000)) >= volume:
            hi = mid
        else:
            lo = mid
    m = hi  # (m - 1/2) / 1000 < L <= (m + 1/2) / 1000
    upper = Fraction(2 * m + 1, 2000)
    lower = Fraction(2 * m - 1, 2000)
    if t.water(upper - MARGIN) <= volume:  # L >= upper - 10^-6
        return None
    if t.water(lower + MARGIN) >= volume:  # L <= lower + 10^-6
        return None
    return m


def volume_at(t: Trenches, level: int) -> int:
    return int(t.water(Fraction(level)))


def make(rng: random.Random, kind: str):
    if kind == "single":
        return [(7, 3)], 100
    if kind == "small":
        tr = [(rng.randint(0, 100), rng.randint(1, 10)) for _ in range(100)]
        t = Trenches(tr)
        return tr, volume_at(t, sorted(h for h, _ in tr)[50]) + rng.randint(1, 50)
    if kind == "wide_max_v":
        tr = [(rng.randint(0, H_MAX), rng.randint(1, W_MAX)) for _ in range(100)]
        return tr, V_MAX
    if kind == "integer_level":
        tr = [(rng.randint(0, 10**6), rng.randint(1, W_MAX)) for _ in range(5000)]
        t = Trenches(tr)
        level = sorted(h for h, _ in tr)[1700] + 1
        return tr, volume_at(t, level)  # water at an integer level is an integer
    if kind == "one_unit":
        low = rng.randint(10**8, 9 * 10**8)
        tr = [(low + rng.randint(0, 10**6), rng.randint(1, W_MAX)) for _ in range(4997)]
        tr += [(low, 3), (low, 5), (low, 9)]  # the three lowest trenches share the floor
        return tr, 1
    if kind == "top":
        return [(H_MAX, 1)], V_MAX  # L = 2 * 10^9 exactly
    if kind == "equal_high":
        tr = [(H_MAX, W_MAX)] * 100000
        return tr, 987654321987654321
    if kind == "equal_low":
        tr = [(0, 1)] * 100000
        return tr, V_MAX
    if kind == "high_partial":
        tr = [(rng.randint(H_MAX - 10**5, H_MAX), rng.randint(1, W_MAX)) for _ in range(60000)]
        t = Trenches(tr)
        return tr, volume_at(t, H_MAX - 5 * 10**4) + rng.randint(1, 10**9)  # about half are dry
    if kind == "short":
        tr = [(rng.randint(0, 1000), rng.randint(1, 10)) for _ in range(100000)]
        t = Trenches(tr)
        return tr, volume_at(t, 400) + rng.randint(1, 10**6)
    raise SystemExit(f"unknown kind {kind}")


def main() -> None:
    out = Path(sys.argv[1])
    kinds = ["single", "small", "wide_max_v", "integer_level", "one_unit", "top",
             "equal_high", "equal_low", "high_partial", "short"]
    for index, kind in enumerate(kinds, start=1):
        rng = random.Random(20261205 + 200 + index)
        tr, volume = make(rng, kind)
        rng.shuffle(tr)
        t = Trenches(tr)
        step = -1 if volume == V_MAX else 1
        while rounded_level(t, volume) is None:
            volume += step
        n = len(tr)
        assert 1 <= n <= 10**5 and 1 <= volume <= V_MAX
        assert all(0 <= h <= H_MAX and 1 <= w <= W_MAX for h, w in tr)
        assert t.water(Fraction(2 * 10**9)) >= volume  # L <= 2 * 10^9
        lines = [f"{n} {volume}"] + [f"{h} {w}" for h, w in tr]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
