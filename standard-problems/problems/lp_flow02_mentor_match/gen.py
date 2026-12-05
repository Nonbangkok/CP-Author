#!/usr/bin/env python3
"""Testcase generator for lp_flow02_mentor_match.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 L, R <= 50 and P <= 500; cases 4-6 L, R <= 200 and P <= 10^4;
cases 7-10 L, R <= 500 and P <= 10^5.

Every case lists some allowed pairs more than once and has students no mentor
may take. Cases 3 and 9 have very few departments, so the one-per-department
rule binds hard and a plain b-matching (capacities only) overcounts; case 3
puts every student in one department, which turns it into a plain matching.
Cases 5 and 8 give every student a department of their own, so only the
capacities matter. Cases 6 and 10 are "ladders": student j may go to mentor j
or j + 1 (plus a little noise), so an augmenting path has to shift a long run
of students along the ladder.
"""

import random
import sys
from pathlib import Path

MAX_LR = 500
MAX_P = 100_000

Case = tuple[int, int, int, list[int], list[int], list[tuple[int, int]]]


def blocks(rng: random.Random, L: int, R: int, G: int, P: int, nb: int, cmax: int,
           cross: float, repeat: float = 0.05) -> Case:
    """Mentors and students fall into `nb` blocks; most allowed pairs stay inside a
    block, a `cross` share joins two random people. Blocks differ in how many
    students each mentor faces, so some blocks run out of mentors (or of
    departments) and the rest have room, and the flow has to move students
    across blocks through the few cross pairs."""
    wm = [0.1 + rng.random() ** 2 for _ in range(nb)]           # independent block sizes,
    ws = [0.1 + rng.random() ** 2 for _ in range(nb)]           # so blocks are unbalanced
    mb = rng.choices(range(nb), weights=wm, k=L)
    sb = rng.choices(range(nb), weights=ws, k=R)
    by_m = [[i + 1 for i in range(L) if mb[i] == b] for b in range(nb)]
    by_s = [[j + 1 for j in range(R) if sb[j] == b] for b in range(nb)]
    live = [b for b in range(nb) if by_m[b] and by_s[b]]
    c = [rng.randint(1, cmax) for _ in range(L)]
    dept = [rng.randint(1, G) for _ in range(R)]
    lonely = set(rng.sample(range(1, R + 1), max(1, R // 25)))     # nobody may take them
    pairs: list[tuple[int, int]] = []
    while len(pairs) < P:
        if pairs and rng.random() < repeat:
            pairs.append(rng.choice(pairs))                       # a repeated pair
            continue
        if rng.random() < cross or not live:
            i, j = rng.randint(1, L), rng.randint(1, R)
        else:
            b = rng.choice(live)
            i, j = rng.choice(by_m[b]), rng.choice(by_s[b])
        if j not in lonely:
            pairs.append((i, j))
    return (L, R, G, c, dept, pairs)


def ladder(rng: random.Random, L: int, R: int, G: int, P: int) -> Case:
    """Student j may go to mentor j or j + 1 (labels shuffled), mentors take one or
    two students; the rest of P is short-range noise and repeats."""
    mperm = list(range(1, L + 1))
    rng.shuffle(mperm)
    sperm = list(range(1, R + 1))
    rng.shuffle(sperm)
    c = [1] * L
    for i in rng.sample(range(L), L // 10):
        c[i] = 2
    dept = [rng.randint(1, G) for _ in range(R)]
    pairs: list[tuple[int, int]] = []
    for j in range(R - 1):                                      # last student: nobody
        a = j % L
        pairs.append((mperm[a], sperm[j]))
        if a + 1 < L:
            pairs.append((mperm[a + 1], sperm[j]))
    while len(pairs) < P:
        if rng.random() < 0.3:
            pairs.append(rng.choice(pairs))
            continue
        j = rng.randrange(R - 1)
        a = min(L - 1, max(0, j % L + rng.randint(-3, 3)))
        pairs.append((mperm[a], sperm[j]))
    rng.shuffle(pairs)
    return (L, R, G, c, dept, pairs)


def validate(case: Case, cap_lr: int, cap_p: int) -> None:
    L, R, G, c, dept, pairs = case
    assert 1 <= L <= cap_lr and 1 <= R <= cap_lr and 1 <= G <= R
    assert len(c) == L and all(1 <= x <= R for x in c)
    assert len(dept) == R and all(1 <= d <= G for d in dept)
    assert 1 <= len(pairs) <= cap_p
    for i, j in pairs:
        assert 1 <= i <= L and 1 <= j <= R


def main() -> None:
    out = Path(sys.argv[1])
    cases: list[tuple[Case, int, int]] = []

    # --- subtask 1: L, R <= 50, P <= 500
    rng = random.Random(20261205 + 601)
    cases.append((blocks(rng, 4, 10, 2, 16, 2, 3, 0.2), 50, 500))
    rng = random.Random(20261205 + 602)
    cases.append((blocks(rng, 20, 50, 5, 300, 4, 4, 0.05), 50, 500))
    rng = random.Random(20261205 + 603)
    cases.append((blocks(rng, 40, 50, 1, 400, 6, 5, 0.03), 50, 500))

    # --- subtask 2: L, R <= 200, P <= 10^4
    rng = random.Random(20261205 + 604)
    cases.append((blocks(rng, 60, 200, 4, 6000, 8, 6, 0.01), 200, 10_000))
    rng = random.Random(20261205 + 605)
    case = blocks(rng, 60, 200, 200, 5000, 8, 5, 0.01)
    case = (case[0], case[1], case[2], case[3], list(range(1, 201)), case[5])
    cases.append((case, 200, 10_000))
    rng = random.Random(20261205 + 606)
    cases.append((ladder(rng, 180, 200, 40, 2000), 200, 10_000))

    # --- subtask 3: L, R <= 500, P <= 10^5
    rng = random.Random(20261205 + 607)
    cases.append((blocks(rng, 150, 500, 5, MAX_P, 12, 6, 0.005), MAX_LR, MAX_P))
    rng = random.Random(20261205 + 608)
    case = blocks(rng, 160, 500, 500, MAX_P, 12, 5, 0.005)
    perm = list(range(1, 501))
    rng.shuffle(perm)
    case = (case[0], case[1], case[2], case[3], perm, case[5])
    cases.append((case, MAX_LR, MAX_P))
    rng = random.Random(20261205 + 609)
    cases.append((blocks(rng, 140, 500, 3, MAX_P, 10, 10, 0.005), MAX_LR, MAX_P))
    rng = random.Random(20261205 + 610)
    cases.append((ladder(rng, 480, 500, 60, 60_000), MAX_LR, MAX_P))

    assert len(cases) == 10
    for index, (case, cap_lr, cap_p) in enumerate(cases, start=1):
        validate(case, cap_lr, cap_p)
        L, R, G, c, dept, pairs = case
        lines = [f"{L} {R} {G} {len(pairs)}", " ".join(map(str, c)), " ".join(map(str, dept))]
        lines += [f"{i} {j}" for i, j in pairs]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
