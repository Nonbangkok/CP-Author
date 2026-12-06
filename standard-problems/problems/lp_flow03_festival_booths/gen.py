#!/usr/bin/env python3
"""Testcase generator for lp_flow03_festival_booths.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 B, T <= 15; cases 4-6 B <= 20 (T up to 200); cases 7-10 B, T <= 200,
sum of k_i <= 10^4 and Q <= 10^4.

Each booth needs tools from a window of nearby tool numbers, so neighbouring
booths share tools; tool costs are heavy-tailed (a few tools cost far more)
and profits are drawn near the share of tool costs a booth would carry. The
seeds are picked so that in every case except case 9 neither "run every
booth" nor "run only the mandatory ones" is optimal (in case 9 running every
booth is exactly optimal).
Tools come in small families whose rules point both ways (cycles: tools that
must be bought together), plus a few rules from a tool to a tool with a higher
number; some rules are listed twice and some booths need no tool. Mandatory
booths need at most 3 tools. Cases 2, 4, 5, 6, 7 and 9 have a negative answer
because of their mandatory booths; cases 5, 7 and 9 use values near 10^9 and
their answers go below -2^31. Case 8 chains the rules through all 200 tools
(tool j only together with tool j + 1), so taking a low-numbered tool drags in
every tool after it. Case 7 (first of the last subtask) has B = 200, sum of
k_i = 8,583 (measured) and Q = 10^4: trying every set of booths is hopeless
there.
"""

import random
import sys
from pathlib import Path

MAX_BT = 200
MAX_K = 10_000
MAX_Q = 10_000
MAX_V = 10**9

Case = tuple[list[int], list[int], list[tuple[int, list[int]]], list[tuple[int, int]]]


def festival(rng: random.Random, B: int, T: int, Q: int, kmax: int, window: int,
             mand: float, vmax: int, greed: float, fam: int = 6, far: float = 0.05,
             dup: float = 0.03) -> Case:
    """Booth i needs 0..kmax tools from a window around tool (i * T / B); p_i is about
    `greed` times the cost of its tools divided by how many booths use them. Tools
    come in families of 1..fam consecutive numbers; most rules join two tools of
    one family (in either direction, so families hold cycles), a `far` share
    points from a tool to a tool up to 2 * window numbers higher. Mandatory booths
    need at most 3 tools, so they do not force most of the tools by themselves."""
    c = [int(vmax * rng.random() ** 3) for _ in range(T)]       # a few tools cost far more
    family = [0] * (T + 1)
    members: list[list[int]] = []
    t = 1
    while t <= T:
        size = min(rng.randint(1, fam), T - t + 1)
        members.append(list(range(t, t + size)))
        for x in range(t, t + size):
            family[x] = len(members) - 1
        t += size
    needs: list[list[int]] = []
    flags: list[int] = []
    for i in range(B):
        centre = i * T // B
        lo, hi = max(1, centre - window), min(T, centre + window)
        flag = 1 if rng.random() < mand else 0
        k = 0 if rng.random() < 0.05 else rng.randint(1, min(kmax, hi - lo + 1))
        if flag:
            k = min(k, 3)                                         # mandatory booths need little
        flags.append(flag)
        needs.append(sorted(rng.sample(range(lo, hi + 1), k)))
    users = [0] * (T + 1)
    for need in needs:
        for x in need:
            users[x] += 1
    booths: list[tuple[int, list[int]]] = []
    p: list[int] = []
    for flag, need in zip(flags, needs):
        share = sum(c[x - 1] / users[x] for x in need)
        value = int(share * greed * rng.uniform(0.1, 1.9)) if need else rng.randint(0, vmax // 10)
        p.append(min(vmax, value))
        booths.append((flag, need))
    rules: list[tuple[int, int]] = []
    big = [m for m in members if len(m) >= 2]
    while len(rules) < Q:
        if rules and rng.random() < dup:
            rules.append(rng.choice(rules))
            continue
        if rng.random() < far or not big:
            a = rng.randint(1, T - 1)
            b = rng.randint(a + 1, min(T, a + 2 * window))
        else:
            a, b = rng.sample(rng.choice(big), 2)
        rules.append((a, b))
    return (p, c, booths, rules)


def validate(case: Case, cap_b: int, cap_t: int) -> None:
    p, c, booths, rules = case
    B, T = len(p), len(c)
    assert 1 <= B <= cap_b <= MAX_BT and 1 <= T <= cap_t <= MAX_BT
    assert len(booths) == B
    assert all(0 <= x <= MAX_V for x in p + c)
    assert sum(len(need) for _, need in booths) <= MAX_K
    for flag, need in booths:
        assert flag in (0, 1)
        assert len(set(need)) == len(need) and all(1 <= t <= T for t in need)
    assert len(rules) <= MAX_Q
    for a, b in rules:
        assert 1 <= a <= T and 1 <= b <= T and a != b


def main() -> None:
    out = Path(sys.argv[1])
    cases: list[tuple[Case, int, int]] = []

    # --- subtask 1: B, T <= 15
    rng = random.Random(20262006)
    cases.append((festival(rng, 8, 8, 6, 3, 2, 0.2, 30, 1.1, fam=3), 15, 15))
    rng = random.Random(20261205 + 702)
    cases.append((festival(rng, 15, 15, 12, 4, 3, 0.25, 100, 0.8, fam=4), 15, 15))
    rng = random.Random(20261205 + 703)
    cases.append((festival(rng, 15, 15, 20, 5, 4, 0.1, 1000, 1.0, fam=5, far=0.1), 15, 15))

    # --- subtask 2: B <= 20
    rng = random.Random(20261909)
    cases.append((festival(rng, 20, 200, 300, 30, 20, 0.1, 10**6, 1.3), 20, MAX_BT))
    rng = random.Random(20261910)
    cases.append((festival(rng, 20, 150, 200, 25, 15, 0.3, MAX_V, 0.8, fam=5), 20, MAX_BT))
    rng = random.Random(20261205 + 706)
    cases.append((festival(rng, 20, 200, 600, 40, 25, 0.05, 10**5, 1.0, fam=8, far=0.08), 20, MAX_BT))

    # --- subtask 3: B, T <= 200
    rng = random.Random(20261205 + 707)
    cases.append((festival(rng, 200, 200, MAX_Q, 99, 50, 0.02, MAX_V, 0.7, fam=8, far=0.0005), MAX_BT, MAX_BT))
    rng = random.Random(20261205 + 708)
    case = festival(rng, 200, 200, 300, 30, 10, 0.0, 10**6, 0.9)
    rules = [(j, j + 1) for j in range(1, 200)] + case[3]
    rng.shuffle(rules)
    cases.append(((case[0], case[1], case[2], rules), MAX_BT, MAX_BT))
    rng = random.Random(20261205 + 709)
    cases.append((festival(rng, 200, 200, 3000, 30, 15, 0.03, MAX_V, 0.9, far=0.005), MAX_BT, MAX_BT))
    rng = random.Random(20261205 + 710)
    cases.append((festival(rng, 200, 200, 5000, 16, 8, 0.0, 10**7, 1.0, fam=8, far=0.002), MAX_BT, MAX_BT))

    assert len(cases) == 10
    for index, (case, cap_b, cap_t) in enumerate(cases, start=1):
        validate(case, cap_b, cap_t)
        p, c, booths, rules = case
        lines = [f"{len(p)} {len(c)} {len(rules)}", " ".join(map(str, p)), " ".join(map(str, c))]
        lines += [" ".join(map(str, [flag, len(need)] + need)) for flag, need in booths]
        lines += [f"{a} {b}" for a, b in rules]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
