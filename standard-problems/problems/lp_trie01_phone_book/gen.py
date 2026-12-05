#!/usr/bin/env python3
"""Testcase generator for lp_trie01_phone_book (Phone Book).

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 Q <= 1,000 and total length <= 10^5; cases 4-6 Q <= 5,000 and total
length <= 10^5; cases 7-10 Q <= 2 * 10^5 and total length <= 10^6.
Covers duplicate names, deleting a name down to count 0 and asking again (the
node stays, the answer is 0), queries that fall off the trie part-way (the
second number still counts the names met before falling off), chains where
every name is a prefix of the next (second number large), and a path 60,000
letters deep. Case 7 (the largest) has 10^5 short names and 10^5 queries over
four letters: the compare-with-everyone slow.cpp needs about 5 * 10^9
comparisons there and must time out. Case 10 is the wide one: 85,000
random 9-10 letter names build about 5.6 * 10^5 trie nodes, so a node pool
sized by the number of operations (2 * 10^5) instead of the total length
overflows there. Testcases must fit the harness's 6 MiB budget, so only
cases 7 and 10 are large.
"""

import random
import sys
from pathlib import Path

MAX_Q = 200_000
MAX_TOTAL = 1_000_000
AZ = "abcdefghijklmnopqrstuvwxyz"

Op = tuple[str, str]


class Book:
    """Builds a valid operation list: '-' only names that are stored."""

    def __init__(self, rng: random.Random) -> None:
        self.rng = rng
        self.ops: list[Op] = []
        self.stored: list[str] = []      # multiset as a list (swap-pop on delete)
        self.total = 0

    def add(self, s: str) -> None:
        self.ops.append(("+", s))
        self.stored.append(s)
        self.total += len(s)

    def remove_random(self) -> None:
        j = self.rng.randrange(len(self.stored))
        s = self.stored[j]
        self.stored[j] = self.stored[-1]
        self.stored.pop()
        self.ops.append(("-", s))
        self.total += len(s)

    def remove(self, s: str) -> None:
        j = self.stored.index(s)
        self.stored[j] = self.stored[-1]
        self.stored.pop()
        self.ops.append(("-", s))
        self.total += len(s)

    def ask(self, p: str) -> None:
        self.ops.append(("?", p))
        self.total += len(p)


def word(rng: random.Random, alpha: str, lo: int, hi: int) -> str:
    return "".join(rng.choice(alpha) for _ in range(rng.randint(lo, hi)))


def query_for(rng: random.Random, b: Book, alpha: str, hi: int) -> str:
    """Mostly a prefix of a stored name, sometimes a stored name plus extra
    letters (falls off or meets prefixes), sometimes random."""
    r = rng.random()
    if b.stored and r < 0.55:
        s = rng.choice(b.stored)
        return s[: rng.randint(1, len(s))]
    if b.stored and r < 0.8:
        return rng.choice(b.stored) + word(rng, alpha, 1, 3)
    return word(rng, alpha, 1, hi)


def mixed(seed: int, q: int, alpha: str, lo: int, hi: int, p_add: float, p_del: float) -> Book:
    rng = random.Random(seed)
    b = Book(rng)
    pool: list[str] = []
    while len(b.ops) < q:
        r = rng.random()
        if r < p_add or not b.stored:
            if pool and rng.random() < 0.3:
                b.add(rng.choice(pool))                    # duplicate name
            else:
                s = word(rng, alpha, lo, hi)
                pool.append(s)
                b.add(s)
        elif r < p_add + p_del:
            b.remove_random()
        else:
            b.ask(query_for(rng, b, alpha, hi))
    return b


def hand() -> Book:
    b = Book(random.Random(0))
    for s in ["a", "aa", "aaa", "ab", "aa", "b"]:
        b.add(s)
    for p in ["a", "aa", "aaaa", "ab", "abc", "b", "c", "ba"]:
        b.ask(p)
    b.remove("aa")
    b.ask("aa")
    b.remove("aa")
    b.ask("aa")                     # count 0 at the node, still there
    b.ask("aaa")
    b.remove("b")
    b.ask("b")
    b.add("b")
    b.add("zzzz")
    b.ask("z")
    b.ask("zzzzz")
    b.remove("aaa")
    b.remove("a")
    b.remove("ab")
    b.remove("b")
    b.remove("zzzz")
    b.ask("a")                      # empty book again: 0 0
    return b


def chain_book(seed: int, q: int, base: int) -> Book:
    """Names are prefixes of each other: 'x' * k for many k, plus a deep path."""
    rng = random.Random(seed)
    b = Book(rng)
    while len(b.ops) < q:
        r = rng.random()
        if r < 0.45 or not b.stored:
            b.add("x" * rng.randint(1, base))
        elif r < 0.55:
            b.remove_random()
        else:
            k = rng.randint(1, base + 2)
            b.ask("x" * k if rng.random() < 0.8 else "x" * k + "y")
    return b


def big_short(seed: int) -> Book:
    """Case 7: 10^5 adds then queries interleaved, lengths 4-6 over 'abcd'."""
    rng = random.Random(seed)
    b = Book(rng)
    adds = 100_000
    for _ in range(20_000):
        b.add(word(rng, "abcd", 4, 6))
    left_adds = adds - 20_000
    left_q = MAX_Q - len(b.ops)
    left_asks = left_q - left_adds
    kinds = ["+"] * left_adds + ["?"] * left_asks
    rng.shuffle(kinds)
    for k in kinds:
        if k == "+":
            b.add(word(rng, "abcd", 4, 6))
        else:
            r = rng.random()
            if r < 0.6:
                s = rng.choice(b.stored)
                b.ask(s[: rng.randint(1, len(s))])
            else:
                b.ask(word(rng, "abcd", 1, 6))
    return b


def deep(seed: int) -> Book:
    """Case 8: one 60,000-letter path; names along it; long queries walk it."""
    rng = random.Random(seed)
    b = Book(rng)
    spine = word(rng, "ab", 60_000, 60_000)
    b.add(spine)
    cuts = sorted(rng.sample(range(1, 200), 30) + rng.sample(range(200, 60_000), 3))
    for c in cuts:
        b.add(spine[:c])
    b.ask(spine)                                   # 34 names are prefixes of it
    b.ask(spine + "c")                             # falls off after the whole spine
    b.ask(spine[:30_000])
    b.remove(spine)
    b.ask(spine)
    while len(b.ops) < 3000:
        r = rng.random()
        if r < 0.4:
            b.add(word(rng, "ab", 1, 20))
        elif r < 0.5 and len(b.stored) > 1:
            b.remove_random()
        else:
            b.ask(spine[: rng.randint(1, 60)] if rng.random() < 0.7 else word(rng, "ab", 1, 25))
    return b


def churn(seed: int) -> Book:
    """Case 9: fill, delete almost everything, refill: many zero counts."""
    rng = random.Random(seed)
    b = Book(rng)
    names = [word(rng, "abcdefgh", 2, 7) for _ in range(15_000)]
    for s in names:
        b.add(s)
    for _ in range(14_000):
        b.remove_random()
    for s in names[:3000]:
        b.ask(s[: rng.randint(1, len(s))])
    for _ in range(8000):
        b.add(rng.choice(names))
    for _ in range(12_000):
        if rng.random() < 0.5:
            b.remove_random()
        else:
            b.ask(query_for(rng, b, "abcdefgh", 7))
    return b


def wide(seed: int) -> Book:
    """Case 10: 85,000 random a-z names of 9-10 letters (about 5.6 * 10^5
    trie nodes), then deletions, short queries and queries that fall off. A
    node pool sized by the number of operations (2 * 10^5) overflows here."""
    rng = random.Random(seed)
    b = Book(rng)
    for _ in range(85_000):
        b.add(word(rng, AZ, 9, 10))
    names = list(b.stored)
    for _ in range(20_000):
        r = rng.random()
        if r < 0.1:
            b.remove_random()
        elif r < 0.7:
            s = rng.choice(names)
            b.ask(s[: rng.randint(1, 3)])
        else:
            b.ask(rng.choice(names) + word(rng, AZ, 1, 2))  # falls off or meets the name
    return b


def validate(b: Book, max_q: int, max_total: int) -> None:
    assert 1 <= len(b.ops) <= max_q <= MAX_Q
    assert b.total <= max_total <= MAX_TOTAL
    assert any(op == "?" for op, _ in b.ops)
    live: dict[str, int] = {}
    for op, s in b.ops:
        assert op in "+-?" and s and all("a" <= ch <= "z" for ch in s)
        if op == "+":
            live[s] = live.get(s, 0) + 1
        elif op == "-":
            assert live.get(s, 0) > 0
            live[s] -= 1


def main() -> None:
    out = Path(sys.argv[1])
    cases: list[tuple[Book, int, int]] = []

    # --- subtask 1: Q <= 1,000, total <= 10^5
    cases.append((hand(), 1000, 100_000))
    cases.append((mixed(20261205 + 1, 1000, "ab", 1, 8, 0.4, 0.15), 1000, 100_000))
    cases.append((chain_book(20261205 + 3, 1000, 90), 1000, 100_000))

    # --- subtask 2: Q <= 5,000, total <= 10^5
    cases.append((mixed(20261205 + 4, 5000, "abc", 1, 12, 0.45, 0.1), 5000, 100_000))
    cases.append((mixed(20261205 + 5, 5000, "abcdefghijklmnopqrstuvwxyz", 8, 30, 0.45, 0.1), 5000, 100_000))
    cases.append((chain_book(20261205 + 6, 5000, 30), 5000, 100_000))

    # --- subtask 3: full
    cases.append((big_short(20261205 + 7), MAX_Q, MAX_TOTAL))     # slow.cpp must TLE here
    cases.append((deep(20261205 + 8), MAX_Q, MAX_TOTAL))
    cases.append((churn(20261205 + 9), MAX_Q, MAX_TOTAL))
    cases.append((wide(20261205 + 10), MAX_Q, MAX_TOTAL))                  # pool sized by Q overflows

    assert len(cases) == 10
    for index, (b, max_q, max_total) in enumerate(cases, start=1):
        validate(b, max_q, max_total)
        lines = [str(len(b.ops))] + [f"{op} {s}" for op, s in b.ops]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
