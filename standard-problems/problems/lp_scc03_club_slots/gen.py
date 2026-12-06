#!/usr/bin/env python3
"""Testcase generator for lp_scc03_club_slots.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 n <= 12 and m <= 50 in every test; cases 4-6 sum n, sum m <= 4,000;
cases 7-10 sum n, sum m <= 5 * 10^4. Every file has many tests so a guessed number
fails. Kinds of test:
  random    rules on random clubs and slots (around m = n they stop holding);
  planted   every rule keeps a hidden schedule, so all m rules can hold;
  late      a planted prefix, then rules that only clash much later;
  loop      a chain l1 -> l2 -> ... -> ln of forced slots over shuffled clubs,
            mixed with planted noise, then "ln forbids l1" and finally a rule
            forcing l1: the last rule closes one cycle through l1, ..., ln and
            not-l1 (a 2n-node path in the implication graph, then an
            (n + 1)-node cycle), so the answer is m - 1;
  self      rules naming one club twice ("x A or x B" always holds,
            "x A or x A" forces x into A).
Case 7 (the first of the last subtask) is one loop test with n = 25,000 and
m = 5 * 10^4 (answer 49,999): the slow.cpp that re-solves every prefix must
time out there, and a recursive DFS would be 5 * 10^4 calls deep. The sums
stop at 5 * 10^4 because the binary search runs about 16 two-SATs per test
and solution.py must stay well inside the judge's Python limit.
"""

import random
import sys
from pathlib import Path

MAX_SUM = 50_000

Rule = tuple[int, str, int, str]


def other(p: str) -> str:
    return "B" if p == "A" else "A"


def random_rules(rng: random.Random, n: int, m: int) -> list[Rule]:
    return [(rng.randint(1, n), rng.choice("AB"), rng.randint(1, n), rng.choice("AB")) for _ in range(m)]


def planted_rule(rng: random.Random, n: int, val: list[str]) -> Rule:
    x, y = rng.randint(1, n), rng.randint(1, n)
    good = (x, val[x])
    second = (y, rng.choice("AB"))
    a, b = (good, second) if rng.random() < 0.5 else (second, good)
    return (a[0], a[1], b[0], b[1])


def planted(rng: random.Random, n: int, m: int) -> list[Rule]:
    val = [""] + [rng.choice("AB") for _ in range(n)]
    return [planted_rule(rng, n, val) for _ in range(m)]


def late(rng: random.Random, n: int, m: int, keep: float) -> list[Rule]:
    head = int(m * keep)
    return planted(rng, n, head) + random_rules(rng, n, m - head)


def loop(rng: random.Random, n: int, m: int) -> list[Rule]:
    """Literals l_i = (club perm[i], slot s[i]); every l_i is false in the hidden schedule."""
    assert n >= 2 and m >= n + 1
    perm = list(range(1, n + 1))
    rng.shuffle(perm)
    s = [rng.choice("AB") for _ in range(n)]
    val = [""] * (n + 1)
    for i in range(n):
        val[perm[i]] = other(s[i])
    chain = [(perm[i], other(s[i]), perm[i + 1], s[i + 1]) for i in range(n - 1)]   # l_i -> l_{i+1}
    noise = [planted_rule(rng, n, val) for _ in range(m - (n - 1) - 2)]
    body = chain + noise
    rng.shuffle(body)
    body.append((perm[n - 1], other(s[n - 1]), perm[0], other(s[0])))             # l_n -> not l_1
    body.append((perm[0], s[0], perm[0], s[0]))                                     # force l_1
    return body


def self_rules(rng: random.Random, n: int, m: int) -> list[Rule]:
    out = []
    for _ in range(m):
        x = rng.randint(1, n)
        r = rng.random()
        if r < 0.3:
            out.append((x, "A", x, "B") if rng.random() < 0.5 else (x, "B", x, "A"))
        elif r < 0.5:
            p = rng.choice("AB")
            out.append((x, p, x, p))
        else:
            out.append((x, rng.choice("AB"), rng.randint(1, n), rng.choice("AB")))
    return out


def mixed_tests(rng: random.Random, count: int, nmax: int, mmax: int) -> list[tuple[int, list[Rule]]]:
    tests = []
    for _ in range(count):
        n = rng.randint(1, nmax)
        m = rng.randint(1, mmax)
        kind = rng.random()
        if kind < 0.3:
            rules = random_rules(rng, n, m)
        elif kind < 0.5:
            rules = planted(rng, n, m)
        elif kind < 0.7:
            rules = late(rng, n, m, rng.random())
        elif kind < 0.85 and n >= 2 and m >= n + 1:
            rules = loop(rng, n, m)
        else:
            rules = self_rules(rng, n, m)
        tests.append((n, rules))
    return tests


def validate(tests: list[tuple[int, list[Rule]]], nmax: int, mmax: int, sum_cap: int) -> None:
    assert 1 <= len(tests) <= 10_000
    assert sum(n for n, _ in tests) <= sum_cap <= MAX_SUM
    assert sum(len(r) for _, r in tests) <= sum_cap
    for n, rules in tests:
        assert 1 <= n <= nmax and 1 <= len(rules) <= mmax
        for x, p, y, q in rules:
            assert 1 <= x <= n and 1 <= y <= n and p in "AB" and q in "AB"


def main() -> None:
    out = Path(sys.argv[1])
    cases = []

    # --- subtask 1: n <= 12, m <= 50 in every test
    rng = random.Random(20261205 + 831)
    tests = [(1, [(1, "A", 1, "B")]), (1, [(1, "A", 1, "A"), (1, "B", 1, "B")]),
             (2, [(1, "A", 2, "A"), (1, "B", 2, "B"), (1, "A", 2, "B"), (1, "B", 2, "A")])]
    tests += mixed_tests(rng, 197, 3, 8)
    cases.append((tests, 12, 50, MAX_SUM))
    rng = random.Random(20261205 + 832)
    cases.append((mixed_tests(rng, 200, 12, 50), 12, 50, MAX_SUM))
    rng = random.Random(20261205 + 833)
    tests = [(n, random_rules(rng, n, rng.randint(n, 50))) for n in [rng.randint(6, 12) for _ in range(100)]]
    tests += [(n, loop(rng, n, rng.randint(n + 1, 50))) for n in [rng.randint(2, 12) for _ in range(100)]]
    rng.shuffle(tests)
    cases.append((tests, 12, 50, MAX_SUM))

    # --- subtask 2: sum n, sum m <= 4,000
    rng = random.Random(20261205 + 834)
    cases.append(([(1500, loop(rng, 1500, 2000)), (1000, random_rules(rng, 1000, 1500))]
                  + mixed_tests(rng, 20, 25, 25), 4000, 4000, 4000))
    rng = random.Random(20261205 + 835)
    cases.append(([(1500, late(rng, 1500, 2500, 0.9))] + mixed_tests(rng, 20, 25, 25), 4000, 4000, 4000))
    rng = random.Random(20261205 + 836)
    cases.append((mixed_tests(rng, 100, 40, 40), 4000, 4000, 4000))

    # --- subtask 3: sum n, sum m <= 5 * 10^4
    rng = random.Random(20261205 + 837)
    cases.append(([(25_000, loop(rng, 25_000, 50_000))], MAX_SUM, MAX_SUM, MAX_SUM))   # slow.cpp must TLE here
    rng = random.Random(20261205 + 838)
    cases.append(([(30_000, random_rules(rng, 30_000, 45_000))] + mixed_tests(rng, 50, 100, 100),
                  MAX_SUM, MAX_SUM, MAX_SUM))
    rng = random.Random(20261205 + 839)
    cases.append(([(15_000, late(rng, 15_000, 20_000, 0.95)), (10_000, planted(rng, 10_000, 15_000))]
                  + mixed_tests(rng, 75, 120, 120), MAX_SUM, MAX_SUM, MAX_SUM))
    rng = random.Random(20261205 + 840)
    cases.append((mixed_tests(rng, 750, 30, 60), MAX_SUM, MAX_SUM, MAX_SUM))

    assert len(cases) == 10
    for index, (tests, nmax, mmax, cap) in enumerate(cases, start=1):
        validate(tests, nmax, mmax, cap)
        lines = [str(len(tests))]
        for n, rules in tests:
            lines.append(f"{n} {len(rules)}")
            lines += [f"{x} {p} {y} {q}" for x, p, y, q in rules]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
