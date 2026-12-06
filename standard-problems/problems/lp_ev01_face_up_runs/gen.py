#!/usr/bin/env python3
"""Testcase generator for lp_ev01_face_up_runs (Face-Up Runs).

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N <= 10; cases 4-6 N <= 18; cases 7-10 N <= 2 * 10^5, q_i <= 10^4.
The random cases mix three kinds of cards: random p/q, certain cards (p = 0
or p = q) and near-certain ones (p = q - 1). Cases 5 and 8 have no card with
p = 0, so the "every card up" term is a non-zero residue there and a solution
that forgets it fails. Cases 3 and 9 have every card certainly up (the answer
is 1, with no group start at all). Case 6 has one sure-down card in the middle
and none at the ends, so the group that wraps from card N to card 1 matters (a
solution that treats the cards as a row fails it). Case 7 is the first
full-size case: walking through all 2^N patterns must time out.
"""

import random
import sys
from pathlib import Path

MAX_N = 200_000
MAX_Q = 10_000


def card(rng: random.Random, max_q: int, zero: float, sure: float, near: float) -> tuple[int, int]:
    q = rng.randint(1, max_q)
    r = rng.random()
    if r < zero:
        return 0, q
    if r < zero + sure:
        return q, q
    if r < zero + sure + near and q >= 2:
        return q - 1, q
    return rng.randint(1 if zero == 0 else 0, q), q


def make(seed: int, n: int, max_q: int, zero: float, sure: float, near: float) -> list[tuple[int, int]]:
    rng = random.Random(5100 + seed)
    return [card(rng, max_q, zero, sure, near) for _ in range(n)]


def main() -> None:
    out = Path(sys.argv[1])
    cases = [
        make(1, 2, 10, 0.1, 0.2, 0.2),
        make(2, 10, 100, 0.15, 0.2, 0.2),
        [(q, q) for q in (1, 2, 5, 3, 7, 10, 4)],
        make(4, 18, 10_000, 0.1, 0.1, 0.2),
        make(5, 18, 50, 0.0, 0.3, 0.4),
        make(6, 7, 1_000, 0.0, 0.4, 0.3) + [(0, 9)] + make(66, 8, 1_000, 0.0, 0.4, 0.3),
        make(7, MAX_N, MAX_Q, 0.1, 0.1, 0.1),
        make(8, 100_000, MAX_Q, 0.0, 0.2, 0.3),
        [(q, q) for q in (random.Random(5109).randint(1, MAX_Q) for _ in range(60_000))],
        make(10, 120_000, 1_000, 0.3, 0.3, 0.1),
    ]
    for index, cards in enumerate(cases, start=1):
        assert 2 <= len(cards) <= MAX_N
        assert all(1 <= q <= MAX_Q and 0 <= p <= q for p, q in cards)
        lines = [str(len(cards))] + [f"{p} {q}" for p, q in cards]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
