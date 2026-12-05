#!/usr/bin/env python3
"""Testcase generator for lp_game01_last_stick_loses (Last Stick Loses).

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 n, Q <= 10; cases 4-6 n, Q <= 20; cases 7-10 n <= 10^6, Q <= 10^5.
Every subtask has a set whose smallest amount is above 1, so some piles get
stuck with sticks left (a win for the player to move under this game's rule):
a DP that only treats the empty pile as a win fails there, and so does the
normal-play DP (stuck = lose).
Cases 4 and 5 use the sets that make plain recursion slowest at n = 20
(every amount from 1 to 18, or most of 1 to 14). Case 7 is the first full-size case: plain
recursion is exponential in n and must time out there.
Only cases 7 and 8 carry 10^5 queries; cases 9 and 10 still need the table up
to 5 * 10^5 but ask fewer queries, to stay inside the 6 MiB budget.
"""

import random
import sys
from pathlib import Path

MAX_N = 1_000_000
MAX_Q = 100_000
MAX_K = 50


def check(amounts, queries, n_cap, q_cap) -> None:
    assert 1 <= len(amounts) <= MAX_K
    assert len(set(amounts)) == len(amounts)
    assert all(1 <= a <= MAX_N for a in amounts)
    assert 1 <= len(queries) <= q_cap <= MAX_Q
    assert all(1 <= n <= n_cap <= MAX_N for n in queries)


def write(path: Path, amounts, queries) -> None:
    lines = [f"{len(amounts)} {len(queries)}", " ".join(map(str, amounts))]
    lines += [str(n) for n in queries]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    out = Path(sys.argv[1])
    cases = []

    # Subtask 1: n, Q <= 10.
    rng = random.Random(1101)
    cases.append(([2, 3], list(range(1, 11)), 10, 10))
    cases.append(([1], [10, 9, 1, 2, 7, 4], 10, 10))
    cases.append(([5, 2, 7, 3], [rng.randint(1, 10) for _ in range(10)], 10, 10))

    # Subtask 2: n, Q <= 20, the sets that make plain recursion slowest.
    rng = random.Random(1102)
    s4 = list(range(1, 19))
    rng.shuffle(s4)
    cases.append((s4, [20] * 12 + [19, 18, 17, 16, 15, 3, 2, 1], 20, 20))
    s5 = [a for a in range(1, 15) if a != 12] + [500_000, 999_999, 21]
    rng.shuffle(s5)
    cases.append((s5, [20 - i % 4 for i in range(20)], 20, 20))
    s6 = [3, 4, 6, 7, 9, 11, 13, 17, 19, 20]
    cases.append((s6, list(range(1, 21)), 20, 20))

    # Subtask 3: full size.
    rng = random.Random(1107)
    s7 = rng.sample(range(1, 61), 50)              # the slow.cpp TLE case
    q7 = [rng.randint(1, MAX_N) for _ in range(MAX_Q)]
    q7[0] = 100                                   # exponential for plain recursion, shallow stack
    cases.append((s7, q7, MAX_N, MAX_Q))

    rng = random.Random(1108)
    s8 = list(range(1000, 1050))                   # stuck for every n < 1000
    rng.shuffle(s8)
    q8 = [rng.randint(1, 3000) if i % 3 == 0 else rng.randint(1, MAX_N) for i in range(MAX_Q)]
    q8[-1] = MAX_N
    cases.append((s8, q8, MAX_N, MAX_Q))

    rng = random.Random(1109)
    s9 = list(range(2, 101, 2))                    # only even amounts: odd piles end stuck at 1
    q9 = [rng.randint(1, MAX_N) for _ in range(30_000)]
    q9[0] = MAX_N
    cases.append((s9, q9, MAX_N, MAX_Q))

    rng = random.Random(1110)
    s10 = sorted(rng.sample(range(1, MAX_N + 1), 49)) + [7]
    s10 = list(dict.fromkeys(s10))
    rng.shuffle(s10)
    q10 = [rng.randint(1, MAX_N) for _ in range(30_000)]
    q10[0] = MAX_N
    cases.append((s10, q10, MAX_N, MAX_Q))

    for index, (amounts, queries, n_cap, q_cap) in enumerate(cases, start=1):
        check(amounts, queries, n_cap, q_cap)
        write(out / f"input{index:02d}.txt", amounts, queries)


if __name__ == "__main__":
    main()
