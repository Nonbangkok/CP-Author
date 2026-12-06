#!/usr/bin/env python3
"""Testcase generator for lp_game02_nim_openings (Nim Openings).

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N, Q <= 1,000; cases 4-6 N, Q <= 5,000; cases 7-10 N, Q <= 10^5.
Updates are a mix of
  * random new sizes (values spread over every bit length, so the top bit of
    X moves around),
  * "balancing" updates x = a_i ^ X that make the XOR 0 (the answer must be 0),
  * emptying a pile (x = 0) and re-setting a pile to its own size.
Some cases keep sizes below 2^4 so many piles share the top bit of X and the
answers get large. Case 7 is the first full-size case (N = Q = 10^5): redoing
every pile after every update needs 10^10 steps and must time out.
Only case 7 has N = Q = 10^5 with large values; the others are smaller so the
ten cases fit the 6 MiB budget.
"""

import random
import sys
from pathlib import Path

MAX_N = 100_000
MAX_Q = 100_000
LIMIT = 1 << 30


def value(rng: random.Random, small: bool) -> int:
    if small:
        return rng.randrange(16)
    bits = rng.randint(0, 30)
    return rng.randrange(1 << bits) if bits else 0


def make_case(rng: random.Random, n: int, q: int, small: bool, balance: float):
    a = [value(rng, small) for _ in range(n)]
    cur = a[:]
    x = 0
    for v in cur:
        x ^= v
    updates = []
    for _ in range(q):
        i = rng.randrange(n)
        r = rng.random()
        if r < balance:
            v = cur[i] ^ x                     # leaves XOR 0
        elif r < balance + 0.05:
            v = 0
        elif r < balance + 0.08:
            v = cur[i]
        else:
            v = value(rng, small)
        x ^= cur[i] ^ v
        cur[i] = v
        updates.append((i + 1, v))
    return a, updates


def check(a, updates, n_cap, q_cap) -> None:
    n = len(a)
    assert 1 <= n <= n_cap <= MAX_N and 1 <= len(updates) <= q_cap <= MAX_Q
    assert all(0 <= v < LIMIT for v in a)
    assert all(1 <= i <= n and 0 <= v < LIMIT for i, v in updates)


def main() -> None:
    out = Path(sys.argv[1])
    plans = [  # (n, q, small values, share of balancing updates, n cap)
        (1, 6, False, 0.3, 1000), (8, 40, True, 0.3, 1000), (1000, 1000, False, 0.25, 1000),
        (5000, 5000, False, 0.2, 5000), (5000, 5000, True, 0.2, 5000), (4999, 5000, False, 0.5, 5000),
        (100_000, 100_000, False, 0.2, MAX_N), (100_000, 30_000, True, 0.2, MAX_N),
        (30_000, 30_000, False, 0.4, MAX_N), (2, 50_000, False, 0.3, MAX_N),
    ]
    for index, (n, q, small, balance, cap) in enumerate(plans, start=1):
        rng = random.Random(1200 + index)
        a, updates = make_case(rng, n, q, small, balance)
        check(a, updates, cap, cap)
        lines = [f"{n} {q}", " ".join(map(str, a))] + [f"{i} {v}" for i, v in updates]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
