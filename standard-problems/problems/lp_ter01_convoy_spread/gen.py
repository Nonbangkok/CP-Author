#!/usr/bin/env python3
"""Testcase generator for lp_ter01_convoy_spread.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 T <= 1,000; cases 4-6 N * T <= 10^7; cases 7-10 N = 50,000 and
T = 10^9, where trying every minute (slow.cpp) must time out on case 7.

Kinds of convoy:
  plateau  two anchor cars with the same speed stay exactly D apart, and every
           other car is inside them from minute t1 to t2; one car enters at t1,
           so the spread is minimal (= D) on a stretch that starts at exactly t1.
           A ternary search that moves lo on a tie skips past t1.
  same     every car has the same speed: the spread never changes, answer t = 0.
  meet     the cars converge on one place around a minute t* deep inside
           [0, T] (case 7) or after T (case 6, so the answer is t = T).
  random   |x| up to 10^9 and |v| up to 10^4, spread up to 2 * 10^13 at t = T.
Case 4 is N = 1 (spread 0 at t = 0).
"""

import random
import sys
from pathlib import Path

X_MAX = 10**9
V_MAX = 10**4


def plateau(rng: random.Random, n: int, t1: int, length: int, width: int, base: int, u: int, s_max: int):
    """Anchors at base + u t and base + width + u t; the others inside on [t1, t1 + length]."""
    assert s_max * length <= width
    cars = [(base - 0, u), (base + width, u)]
    cars.append((base - 1 * t1, u + 1))  # relative position 0 at t1, moving right: enters at t1
    while len(cars) < n:
        s = rng.randint(-s_max, s_max)
        lo_r = max(0, -s * length)
        hi_r = min(width, width - s * length)
        r1 = rng.randint(lo_r, hi_r)
        cars.append((base + r1 - s * t1, u + s))
    return cars


def meet(rng: random.Random, n: int, t_star: int, center: int, speed: int, noise: int):
    cars = []
    for _ in range(n):
        v = rng.randint(-speed, speed)
        cars.append((center - v * t_star + rng.randint(-noise, noise), v))
    return cars


def make(rng: random.Random, n: int, kind: str, **kw):
    if kind == "plateau":
        cars = plateau(rng, n, **kw)
    elif kind == "same":
        u = rng.randint(-V_MAX, V_MAX)
        cars = [(rng.randint(-X_MAX, X_MAX), u) for _ in range(n)]
    elif kind == "meet":
        cars = meet(rng, n, **kw)
    elif kind == "random":
        cars = [(rng.randint(-X_MAX, X_MAX), rng.randint(-V_MAX, V_MAX)) for _ in range(n)]
    else:
        raise SystemExit(f"unknown kind {kind}")
    rng.shuffle(cars)
    for x, v in cars:
        assert abs(x) <= X_MAX and abs(v) <= V_MAX, (x, v)
    return cars


def main() -> None:
    out = Path(sys.argv[1])
    plans = [
        (8, 1000, "plateau", dict(t1=317, length=200, width=1000, base=-500, u=2, s_max=3)),
        (20000, 1000, "random", {}),
        (5000, 1000, "same", {}),
        (1, 10**7, "random", {}),
        (2000, 5000, "plateau", dict(t1=1234, length=3, width=40, base=7, u=-5, s_max=9)),
        (2000, 5000, "meet", dict(t_star=15000, center=3, speed=60, noise=10**5)),
        (50000, 10**9, "meet", dict(t_star=345678901, center=-12345678, speed=2, noise=10**7)),
        (50000, 10**9, "plateau", dict(t1=612345678, length=10**8, width=3 * 10**8, base=-2 * 10**8, u=3, s_max=1)),
        (50000, 10**9, "same", {}),
        (50000, 10**9, "random", {}),
    ]
    for index, (n, last, kind, kw) in enumerate(plans, start=1):
        rng = random.Random(20261205 + 100 + index)
        cars = make(rng, n, kind, **kw)
        lines = [f"{n} {last}"] + [f"{x} {v}" for x, v in cars]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
