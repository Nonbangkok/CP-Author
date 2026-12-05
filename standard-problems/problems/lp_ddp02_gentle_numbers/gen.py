#!/usr/bin/env python3
"""Testcase generator for lp_ddp02_gentle_numbers.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 R <= 10^6; cases 4-6 R <= 10^18 with R - L <= 10^6; cases 7-10 L, R
up to 100 digits. Edge cases for leading zeros and the tight flag:
  * case 1: L = 1, R = 9, D = 0 (single digits only). Every one is gentle, so
    a DP that lets the padding zeros constrain the first real digit prints 0
    or 1 instead of 9;
  * cases 2 and 7: L = 1 (so L - 1 = 0) and R a power of ten (10^6, 10^99);
  * case 4: R = 10^18, itself gentle for D = 1 and even;
  * case 5: the range crosses 10^12, so 12- and 13-digit numbers mix;
  * case 8: L = 10^49, so L - 1 borrows through 49 zeros and gets shorter;
    D = 9 and M = 50 make the answer a plain count of multiples of 50;
  * case 9: L and R are both gentle and share a 75-digit prefix, so the
    tight path is long and the range holds many answers;
  * case 10: D = 0, so only repdigits (7, 55, 888, ...) count, of every
    length up to 100: padding zeros must not block the shorter ones.
Case 7 is where slow.cpp (a 64-bit walk over [L, R]) must time out; cases 2
and 4-6 (about 10^6 numbers each) are its heaviest before that.
"""

import random
import sys
from pathlib import Path

MAX_DIGITS = 100


def gentle_walk(rng: random.Random, length: int, d: int, first: int = 0) -> str:
    """A gentle digit string; it starts within d of `first` when first > 0."""
    if first:
        digits = [rng.randint(max(0, first - d), min(9, first + d))]
    else:
        digits = [rng.randint(1, 9)]
    while len(digits) < length:
        last = digits[-1]
        digits.append(rng.randint(max(0, last - d), min(9, last + d)))
    return "".join(map(str, digits))


def random_number(rng: random.Random, length: int) -> int:
    return rng.randint(10 ** (length - 1), 10**length - 1)


def main() -> None:
    out = Path(sys.argv[1])
    cases: list[tuple[int, int, int, int, int]] = []     # (L, R, D, M, subtask)

    # --- subtask 1: R <= 10^6
    cases.append((1, 9, 0, 1, 1))                         # single digits: 9
    cases.append((1, 10**6, 1, 7, 1))
    rng = random.Random(20261205 + 221)
    cases.append((rng.randint(1, 1000), rng.randint(800_000, 10**6), 2, 3, 1))

    # --- subtask 2: R <= 10^18, R - L <= 10^6
    cases.append((10**18 - 10**6, 10**18, 1, 2, 2))       # R = 10^18 counts
    cases.append((10**12 - 500_000, 10**12 + 500_000, 2, 9, 2))
    rng = random.Random(20261205 + 222)
    lo = int(gentle_walk(rng, 12, 3)) * 10**6 + rng.randint(0, 10**6 - 1)
    cases.append((lo, lo + 10**6, 3, 13, 2))

    # --- subtask 3: up to 100 digits
    cases.append((1, 10**99, 2, 47, 3))                   # slow.cpp must time out here
    rng = random.Random(20261205 + 223)
    cases.append((10**49, random_number(rng, MAX_DIGITS), 9, 50, 3))
    rng = random.Random(20261205 + 224)
    prefix = gentle_walk(rng, 75, 1)
    a = prefix + gentle_walk(rng, 25, 1, int(prefix[-1]))
    b = prefix + gentle_walk(rng, 25, 1, int(prefix[-1]))
    lo, hi = sorted((int(a), int(b)))
    cases.append((lo, hi, 1, 37, 3))
    cases.append((1, 10**MAX_DIGITS - 1, 0, 7, 3))        # repdigits only

    assert len(cases) == 10
    for index, (lo, hi, d, m, sub) in enumerate(cases, start=1):
        assert 1 <= lo <= hi < 10**MAX_DIGITS and 0 <= d <= 9 and 1 <= m <= 50
        if sub == 1:
            assert hi <= 10**6
        if sub == 2:
            assert hi <= 10**18 and hi - lo <= 10**6
        text = f"{lo}\n{hi}\n{d} {m}\n"
        (out / f"input{index:02d}.txt").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
