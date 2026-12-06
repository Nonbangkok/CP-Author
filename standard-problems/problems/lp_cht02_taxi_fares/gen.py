#!/usr/bin/env python3
"""Testcase generator for lp_cht02_taxi_fares (Taxi Fares).

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 Q <= 1,000; cases 4-6 Q <= 5,000; cases 7-10 Q up to 10^5.
A company is drawn from one of these kinds:
  * random: a random range, a slope b in [-10^6, 10^6] (often small), and a
    flag fall a just large enough that no fare in the range is negative, plus
    something extra;
  * curve:  b = -p and a = 5 * 10^11 + floor(p^2 / 2) for a random p, so each
    line is the cheapest only near d = p and every line is on the lower
    envelope (in random order an add changes only about 6 tree nodes,
    measured on case 8);
  * tangent: a curve line whose p is larger than the previous company's,
    with odd range ends, so an add changes about 18 tree nodes (measured on
    case 2, the only case that uses it);
  * same:   one shared slope, so many companies have equal slopes;
  * point:  lo = hi.
Cancels (3) only come while at least one company is active, and the share of
cancels varies: case 9 adds and cancels in long waves so the rollback undoes
deep insertions again and again, and case 2 does the same with tangent lines
in short waves of up to 100 companies, so a rollback that forgets part of an
add already fails the first subtask. Asks favour distances near recent ranges,
and some distances have no company at all (answer -1). Case 7 is the first
full case and the only one with Q = 10^5: 40,000 companies come first and stay
active while about 59,000 asks follow, so scanning every company per ask
(about 2 * 10^9 checks) must time out. Fares have up to 13 digits and the
testcases (inputs and outputs) must fit the harness's 6 MiB budget, so cases
8-10 have Q = 50,000.
"""

import random
import sys
from pathlib import Path

MAX_Q = 100_000
D = 10**6
MAX_A = 10**12
MAX_B = 10**6


def company(rng: random.Random, kind: str, dmax: int, shared_b: int):
    if kind == "point":
        lo = hi = rng.randint(1, dmax)
    elif rng.random() < 0.15:
        lo, hi = 1, dmax
    else:
        lo = rng.randint(1, dmax)
        hi = min(dmax, lo + int(dmax * rng.random() ** 2))
    if kind == "curve":
        p = rng.randint(0, MAX_B)
        return 5 * 10**11 + p * p // 2, -p, lo, hi
    if kind == "same":
        b = shared_b
    elif rng.random() < 0.5:
        b = rng.randint(-50, 50)
    else:
        b = rng.randint(-MAX_B, MAX_B)
    low = min(b * lo, b * hi)                  # the cheapest a + b d in the range is a + low
    a = max(0, -low)
    a += rng.randint(0, 1000) if rng.random() < 0.5 else rng.randint(0, MAX_A - a)
    return a, b, lo, hi


def tangent(rng: random.Random, p: int, dmax: int):
    """A curve line at p with odd range ends, for the ordered (increasing p) case."""
    lo, hi = sorted((rng.randint(1, dmax - 1) | 1, rng.randint(1, dmax - 1) | 1))
    return 5 * 10**11 + p * p // 2, -p, lo, hi


def make_case(rng: random.Random, q: int, dmax: int, kinds, p_add: float, p_cancel: float,
              waves: bool = False, fill: int = 0, peak: int = 2000):
    shared_b = rng.randint(-1000, 1000)
    ops = []
    stack = []
    recent = [1]
    last_p = [0]

    def add():
        kind = rng.choice(kinds)
        if kind == "tangent":
            last_p[0] = min(MAX_B, last_p[0] + rng.randint(1, 2000))
            a, b, lo, hi = tangent(rng, last_p[0], dmax)
        else:
            a, b, lo, hi = company(rng, kind, dmax, shared_b)
        ops.append((1, a, b, lo, hi))
        stack.append((lo, hi))
        recent.extend((lo, hi))
        if len(recent) > 20:
            del recent[:2]

    def ask():
        if rng.random() < 0.5:
            d = min(dmax, max(1, rng.choice(recent) + rng.randint(-3, 3)))
        else:
            d = rng.randint(1, dmax)
        ops.append((2, d))

    for _ in range(fill):                      # a block of adds first
        add()
    going_up = True
    while len(ops) < q:
        if waves:                              # add up to ~deep, cancel down to ~0, repeat
            if going_up and len(stack) > peak:
                going_up = False
            elif not going_up and len(stack) < 10:
                going_up = True
            r = rng.random()
            if r < 0.3:
                ask()
            elif going_up:
                add()
            else:
                ops.append((3,))
                stack.pop()
            continue
        r = rng.random()
        if r < p_add:
            add()
        elif r < p_add + p_cancel and stack:
            ops.append((3,))
            stack.pop()
        else:
            ask()
    ops = ops[:q]
    if not any(o[0] == 2 for o in ops):
        ops[-1] = (2, rng.randint(1, dmax))
    return ops


def check(ops) -> None:
    assert 1 <= len(ops) <= MAX_Q
    active = 0
    for o in ops:
        if o[0] == 1:
            _, a, b, lo, hi = o
            assert 0 <= a <= MAX_A and -MAX_B <= b <= MAX_B and 1 <= lo <= hi <= D
            assert a + b * lo >= 0 and a + b * hi >= 0
            active += 1
        elif o[0] == 2:
            assert 1 <= o[1] <= D
        else:
            assert o == (3,) and active > 0
            active -= 1
    assert any(o[0] == 2 for o in ops)


def main() -> None:
    out = Path(sys.argv[1])
    allk = ["random", "random", "curve", "same", "point"]
    plans = [  # (q, max distance, kinds, P(add), P(cancel), waves, adds first[, wave peak])
        (12, 20, ["random", "same"], 0.4, 0.2, False, 0),
        (1000, D, ["tangent"], 0.0, 0.0, True, 0, 100),
        (1000, D, ["same"], 0.5, 0.05, False, 0),
        (5000, D, ["curve"], 0.5, 0.1, False, 0),
        (5000, 5000, allk, 0.35, 0.3, False, 0),
        (5000, D, allk, 0.0, 0.0, True, 0),
        (MAX_Q, D, allk, 0.0, 0.02, False, 40_000),
        (50_000, D, ["curve"], 0.5, 0.05, False, 0),
        (50_000, D, ["curve", "random"], 0.0, 0.0, True, 0),
        (50_000, 300_000, allk, 0.4, 0.2, False, 0),
    ]
    for index, (q, dmax, kinds, p_add, p_cancel, waves, fill, *peak) in enumerate(plans, start=1):
        rng = random.Random(20261206 + index)
        ops = make_case(rng, q, dmax, kinds, p_add, p_cancel, waves, fill, *peak)
        check(ops)
        text = f"{len(ops)}\n" + "\n".join(" ".join(map(str, o)) for o in ops) + "\n"
        (out / f"input{index:02d}.txt").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
