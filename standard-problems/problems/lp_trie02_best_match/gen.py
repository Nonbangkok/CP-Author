#!/usr/bin/env python3
"""Testcase generator for lp_trie02_best_match (Best Match).

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N, Q <= 100; cases 4-6 N, Q <= 1,000 and total length <= 10^5;
cases 7-10 total length <= 10^6 (so N + Q <= 10^6).
Covers duplicate stored words, queries whose first letter no word has (answer
0 and N), queries equal to a stored word, queries running past the end of a
stored word (stop at the word's end even if a longer word continues another
way), queries that are prefixes of many words, a single stored word, and a
path 40,000 letters deep. Case 7 (the largest) has 10^5 short words and 10^5
queries over four letters: the compare-with-every-word slow.cpp needs about
10^10 comparisons there and must time out. Case 10 is the wide one: 85,000
random 9-10 letter words build about 5.6 * 10^5 trie nodes, so a node pool
sized by the number of words or queries instead of the total length
overflows there. Testcases must fit the harness's 6 MiB budget, so only
cases 7 and 10 are large.
"""

import random
import sys
from pathlib import Path

MAX_TOTAL = 1_000_000
AZ = "abcdefghijklmnopqrstuvwxyz"


def word(rng: random.Random, alpha: str, lo: int, hi: int) -> str:
    return "".join(rng.choice(alpha) for _ in range(rng.randint(lo, hi)))


def queries_for(rng: random.Random, words: list[str], q: int, alpha: str, lo: int, hi: int) -> list[str]:
    out = []
    for _ in range(q):
        r = rng.random()
        w = rng.choice(words)
        if r < 0.3:
            out.append(w[: rng.randint(1, len(w))] + word(rng, alpha, 0, 3))
        elif r < 0.45:
            out.append(w)                                    # a stored word
        elif r < 0.6:
            out.append(w + word(rng, alpha, 1, 4))           # runs past its end
        else:
            out.append(word(rng, alpha, lo, hi))
    return out


def rand_case(seed: int, n: int, q: int, alpha: str, lo: int, hi: int, dup: float = 0.2) -> tuple[list[str], list[str]]:
    rng = random.Random(seed)
    words: list[str] = []
    for _ in range(n):
        if words and rng.random() < dup:
            words.append(rng.choice(words))
        else:
            words.append(word(rng, alpha, lo, hi))
    return words, queries_for(rng, words, q, alpha, lo, hi)


def hand() -> tuple[list[str], list[str]]:
    words = ["car", "cart", "card", "care", "cat", "dog", "do", "car"]
    queries = ["car", "cars", "ca", "cab", "c", "x", "dot", "do", "dogs", "carton", "cardigan", "a", "zzz"]
    return words, queries


def single(seed: int) -> tuple[list[str], list[str]]:
    rng = random.Random(seed)
    w = word(rng, "ab", 30, 30)
    words = [w]
    queries = [w, w + "a", w[:10], "b" * 5, "a" * 5, w[:15] + ("a" if w[15] == "b" else "b"), "c"]
    queries += [word(rng, "ab", 1, 35) for _ in range(40)]
    return words, queries


def no_first_letter(seed: int) -> tuple[list[str], list[str]]:
    """Words use a-m only; half the queries start with n-z (answer 0 N)."""
    rng = random.Random(seed)
    words = [word(rng, "abcdefghijklm", 3, 40) for _ in range(1000)]
    queries = []
    for _ in range(1000):
        if rng.random() < 0.5:
            queries.append(word(rng, "nopqrstuvwxyz", 1, 10))
        else:
            w = rng.choice(words)
            queries.append(w[: rng.randint(1, len(w))] + word(rng, AZ, 0, 3))
    return words, queries


def big_short(seed: int) -> tuple[list[str], list[str]]:
    rng = random.Random(seed)
    words = [word(rng, "abcd", 3, 6) for _ in range(100_000)]
    queries = []
    for _ in range(100_000):
        if rng.random() < 0.5:
            w = rng.choice(words)
            queries.append(w[: rng.randint(1, len(w))] + word(rng, "abcde", 0, 2))
        else:
            queries.append(word(rng, "abcde", 1, 6))
    return words, queries


def deep(seed: int) -> tuple[list[str], list[str]]:
    rng = random.Random(seed)
    spine = word(rng, "ab", 40_000, 40_000)
    words = [spine, spine[:15_000]]
    words += [spine[: rng.randint(1, 100)] + word(rng, "ab", 1, 5) for _ in range(3000)]
    queries = [spine, spine + "a", spine[:39_999] + ("a" if spine[39_999] == "b" else "b"), spine[:15_000] + "c"]
    queries += [spine[: rng.randint(1, 120)] + word(rng, "abc", 0, 3) for _ in range(3000)]
    return words, queries


def wide(seed: int) -> tuple[list[str], list[str]]:
    """Case 10: 85,000 random a-z words of 9-10 letters (about 5.6 * 10^5 trie
    nodes) and 25,000 short or overlong queries. A node pool sized by N + Q
    or by 2 * 10^5 overflows here."""
    rng = random.Random(seed)
    words = [word(rng, AZ, 9, 10) for _ in range(85_000)]
    queries = []
    for _ in range(25_000):
        r = rng.random()
        w = rng.choice(words)
        if r < 0.5:
            queries.append(w[: rng.randint(1, 4)])
        elif r < 0.8:
            queries.append(w + word(rng, AZ, 1, 2))
        else:
            queries.append(word(rng, AZ, 1, 6))
    return words, queries


def validate(words: list[str], queries: list[str], cap_nq: int, cap_total: int) -> None:
    assert 1 <= len(words) <= cap_nq and 1 <= len(queries) <= cap_nq
    total = sum(map(len, words)) + sum(map(len, queries))
    assert total <= cap_total <= MAX_TOTAL
    for s in words + queries:
        assert s and all("a" <= ch <= "z" for ch in s)


def main() -> None:
    out = Path(sys.argv[1])
    cases: list[tuple[tuple[list[str], list[str]], int, int]] = []

    # --- subtask 1: N, Q <= 100
    cases.append((hand(), 100, MAX_TOTAL))
    cases.append((single(20261205 + 22), 100, MAX_TOTAL))
    cases.append((rand_case(20261205 + 23, 100, 100, "abc", 1, 10), 100, MAX_TOTAL))

    # --- subtask 2: N, Q <= 1,000, total <= 10^5
    cases.append((rand_case(20261205 + 24, 1000, 1000, "ab", 5, 40), 1000, 100_000))
    cases.append((no_first_letter(20261205 + 25), 1000, 100_000))
    cases.append((rand_case(20261205 + 26, 1000, 1000, AZ, 15, 50, dup=0.4), 1000, 100_000))

    # --- subtask 3: full
    cases.append((big_short(20261205 + 27), 1_000_000, MAX_TOTAL))   # slow.cpp must TLE here
    cases.append((deep(20261205 + 28), 1_000_000, MAX_TOTAL))
    cases.append((rand_case(20261205 + 29, 30_000, 30_000, "abcdefgh", 2, 8, dup=0.3), 1_000_000, MAX_TOTAL))
    cases.append((wide(20261205 + 30), 1_000_000, MAX_TOTAL))                 # pool sized by count overflows

    assert len(cases) == 10
    for index, ((words, queries), cap_nq, cap_total) in enumerate(cases, start=1):
        validate(words, queries, cap_nq, cap_total)
        lines = [f"{len(words)} {len(queries)}"] + words + queries
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
