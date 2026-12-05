#!/usr/bin/env python3
"""Testcase generator for lp_cht03_monster_gauntlet (Monster Gauntlet).

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N <= 1,000; cases 4-6 N <= 5,000; cases 7-10 N up to 10^5.
Strengths: a share of the monsters heal (s < 0), so the prefix sums S, the
query points, go up and down; in case 10 nobody heals (S only rises) and in
case 9 S swings in long waves between large positive and negative values.
Weapon factors: random, from a few values only (cases 2, 5 and 8: many lines
with the same slope), or rising (case 6: slopes in sorted order, which a
student's monotone hull might wrongly rely on together with the queries).
Fees are drawn around k times a typical fight cost for a per-case k, so the
best route re-arms some of the time but not at every monster (with nobody
healing, case 10, or rising factors, case 6, a few re-arms are all that pays). Case 3 has
the extreme values (|s| = 10^5, f = F = 10^5, u up to 10^10). Case 7 is the
first full case and the only one with N = 10^5, so an O(N^2) dp must time
out there; the testcases must fit the harness's 6 MiB budget, so cases 8-10
have N = 30,000.
"""

import random
import sys
from pathlib import Path

MAX_N = 100_000
MAX_S = 10**5
MAX_F = 10**5
MAX_U = 10**10


def strengths(rng: random.Random, n: int, kind: str, smax: int, heal: float) -> list[int]:
    if kind == "waves":                        # long runs up, long runs down
        out = []
        while len(out) < n:
            sign = 1 if rng.random() < 0.5 else -1
            out += [sign * rng.randint(smax // 2, smax) for _ in range(rng.randint(100, 3000))]
        return out[:n]
    return [(-1 if rng.random() < heal else 1) * rng.randint(0, smax) for _ in range(n)]


def factors(rng: random.Random, n: int, kind: str, fmax: int) -> list[int]:
    if kind == "few":                          # many equal slopes
        pool = [rng.randint(1, fmax) for _ in range(4)]
        return [rng.choice(pool) for _ in range(n)]
    if kind == "rising":
        return sorted(rng.randint(1, fmax) for _ in range(n))
    return [rng.randint(1, fmax) for _ in range(n)]


def make_case(rng: random.Random, n: int, skind: str, heal: float, fkind: str, k: float,
              smax: int = MAX_S, fmax: int = MAX_F):
    s = strengths(rng, n, skind, smax, heal)
    f = factors(rng, n, fkind, fmax)
    typical = max(1, sum(abs(x) for x in s) // n) * max(1, sum(f) // n)
    cap = min(MAX_U, int(k * typical))
    u = [rng.randint(0, cap) for _ in range(n)]
    F = rng.randint(1, fmax)
    return F, s, f, u


def check(n: int, F: int, s, f, u) -> None:
    assert 1 <= n <= MAX_N and len(s) == len(f) == len(u) == n
    assert 1 <= F <= MAX_F
    assert all(-MAX_S <= x <= MAX_S for x in s)
    assert all(1 <= x <= MAX_F for x in f)
    assert all(0 <= x <= MAX_U for x in u)


def main() -> None:
    out = Path(sys.argv[1])
    plans = [  # (n, strengths, share that heal, factors, k = fee in typical fights, max |s|, max f)
        (8, "random", 0.4, "random", 1, 20, 9),
        (1000, "random", 0.3, "few", 8, MAX_S, MAX_F),
        (1000, None, 0.0, None, 0, MAX_S, MAX_F),           # extreme values, set below
        (5000, "random", 0.4, "random", 20, MAX_S, MAX_F),
        (5000, "random", 0.45, "few", 5, 1000, MAX_F),
        (5000, "random", 0.45, "rising", 0.2, MAX_S, 1000),
        (MAX_N, "random", 0.35, "random", 40, MAX_S, MAX_F),
        (30_000, "random", 0.5, "few", 15, MAX_S, MAX_F),
        (30_000, "waves", 0.0, "random", 60, MAX_S, MAX_F),
        (30_000, "random", 0.0, "random", 0.3, 100, 100),
    ]
    for index, (n, skind, heal, fkind, k, smax, fmax) in enumerate(plans, start=1):
        rng = random.Random(20261207 + index)
        if index == 3:                         # extremes: every |s|, f and F at the bound
            s = [MAX_S if rng.random() < 0.6 else -MAX_S for _ in range(n)]
            f = [MAX_F if rng.random() < 0.5 else rng.randint(1, MAX_F) for _ in range(n)]
            u = [rng.choice([0, MAX_U, rng.randint(0, MAX_U)]) for _ in range(n)]
            F = MAX_F
        else:
            F, s, f, u = make_case(rng, n, skind, heal, fkind, k, smax, fmax)
        check(n, F, s, f, u)
        text = f"{n} {F}\n" + " ".join(map(str, s)) + "\n" + " ".join(map(str, f)) + "\n" + " ".join(map(str, u)) + "\n"
        (out / f"input{index:02d}.txt").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
