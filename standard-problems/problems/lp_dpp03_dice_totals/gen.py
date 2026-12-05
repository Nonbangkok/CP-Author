#!/usr/bin/env python3
"""Testcase generator for lp_dpp03_dice_totals.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N, S <= 100 (F_i <= 3,000); cases 4-6 N, S <= 600 and F_i <= 200;
cases 7-10 N, S, F_i <= 3,000. Covers N = S = 1 with one single-faced die,
N > S (answer 0), faces far larger than S, many single-faced dice, all faces
equal (200, and 3,000 where the count is a binomial coefficient far past
10^9 + 7), tiny faces (1 or 2), N = 599 and S = 600 (the answer is the number
of dice with at least two faces) and N = S = 3,000 (one way). slow.cpp tries
all F_i faces for every die and total: cases 2 and 4 (about 1.5 * 10^7 and
2.4 * 10^7 steps) are its heaviest before subtask 3, and case 7 (N = 1,500,
S = 3,000, about 7 * 10^9 steps) must time out.
"""

import random
import sys
from pathlib import Path

MAX_N = 3000
MAX_S = 3000
MAX_F = 3000


def main() -> None:
    out = Path(sys.argv[1])
    cases: list[tuple[int, list[int], int, int]] = []

    # --- subtask 1: N, S <= 100
    cases.append((1, [1], 100, MAX_F))                                                    # 1 way
    rng = random.Random(20261204 + 541)
    cases.append((99, [rng.randint(1, MAX_F) for _ in range(100)], 100, MAX_F))           # N > S: 0
    rng = random.Random(20261204 + 542)
    cases.append((100, [rng.randint(1, MAX_F) for _ in range(60)], 100, MAX_F))

    # --- subtask 2: N, S <= 600, F_i <= 200
    cases.append((600, [200] * 200, 600, 200))                                            # every face 200
    rng = random.Random(20261204 + 543)
    cases.append((600, [rng.choice([1, 1, 2, 3, 4, 6, 8]) for _ in range(300)], 600, 200))
    rng = random.Random(20261204 + 544)
    faces = [rng.randint(2, 200) for _ in range(599)]
    for i in rng.sample(range(599), 150):
        faces[i] = 1
    cases.append((600, faces, 600, 200))                                                  # 449: one die shows 2

    # --- subtask 3: N, S <= 3,000
    rng = random.Random(20261204 + 545)
    cases.append((MAX_S, [rng.randint(1, MAX_F) for _ in range(1500)], MAX_S, MAX_F))     # slow.cpp must TLE here
    cases.append((MAX_S, [MAX_F] * 1000, MAX_S, MAX_F))                                   # C(2999, 999) mod p
    rng = random.Random(20261204 + 546)
    cases.append((2500, [rng.randint(1, 2) for _ in range(2000)], MAX_S, MAX_F))
    cases.append((MAX_S, [MAX_F] * MAX_N, MAX_S, MAX_F))                                  # N = S: one way

    assert len(cases) == 10
    for index, (s, faces, cap, cap_f) in enumerate(cases, start=1):
        n = len(faces)
        assert 1 <= n <= cap <= MAX_N and 1 <= s <= cap <= MAX_S
        assert all(1 <= f <= cap_f <= MAX_F for f in faces)
        lines = [f"{n} {s}", " ".join(map(str, faces))]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
