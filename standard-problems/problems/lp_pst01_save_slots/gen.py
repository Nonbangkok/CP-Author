#!/usr/bin/env python3
"""Testcase generator for lp_pst01_save_slots (Save Slots).

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N, Q <= 1,000; cases 4-6 N, Q <= 5,000; cases 7-10 N, Q <= 10^5.
Powers are 1..10^6. The generator first picks every decoded operation
(type, save v, and i x or l r), then answers all type-2 operations itself
OFFLINE: it builds the tree of saves (save -> the save it was copied from)
and walks it depth-first with ONE ordinary (max, count) segment tree,
applying a save's change on the way down and undoing it on the way up. That
is exactly the shortcut the encoding is there to block, and a different
method from solution.cpp, so the two check each other. Only then does it
write operation j encoded with the key z = max + count of the last type-2
answer before it (0 before the first): v' = (v + t * V) xor z for a random
t >= 0 (V = saves so far, so v' mod V after the xor gives v back), and the
other two numbers xor z. A solution that reads ahead cannot decode anything.
Covers N = 1, a slot rewritten with the power it already has, many ties for
the maximum (small powers), queries on save 0 after many saves, saves copied
from old saves (a bushy tree of saves), a deep chain of saves, l = r, the
full range, ranges of length 2^k - 1, 2^k, 2^k + 1, and v' far above V.
Case 7 (the largest) has N = Q = 10^5: a chain of 5 * 10^4 saves queried
over long ranges, so the chain-walking slow.cpp needs about 4 * 10^9 steps
and must time out. Testcases must fit the harness's 6 MiB budget, so only
case 7 is full size.
"""

import random
import sys
from pathlib import Path

MAX_N = 100_000
MAX_Q = 100_000
MAX_A = 10**6
ENC_LIMIT = 1 << 21  # every encoded number is < 2^21

Op = tuple[int, int, int, int]  # (1, v, i, x) or (2, v, l, r), decoded
Case = tuple[list[int], list[Op]]


def answers(a: list[int], ops: list[Op]) -> list[tuple[int, int] | None]:
    """(max, count) for every type-2 op, offline over the tree of saves."""
    n = len(a)
    size = 1
    while size < n:
        size *= 2
    mx = [0] * (2 * size)
    cn = [0] * (2 * size)
    for i, v in enumerate(a):
        mx[size + i] = v
        cn[size + i] = 1

    def pull(p: int) -> None:
        l, r = 2 * p, 2 * p + 1
        if mx[l] > mx[r]:
            mx[p], cn[p] = mx[l], cn[l]
        elif mx[l] < mx[r]:
            mx[p], cn[p] = mx[r], cn[r]
        else:
            mx[p], cn[p] = mx[l], cn[l] + cn[r]

    for p in range(size - 1, 0, -1):
        pull(p)

    def set_leaf(i: int, x: int) -> int:
        p = size + i - 1
        old = mx[p]
        mx[p] = x
        p //= 2
        while p:
            pull(p)
            p //= 2
        return old

    def query(l: int, r: int) -> tuple[int, int]:
        best = cnt = 0
        lo, hi = l - 1 + size, r + size
        while lo < hi:
            if lo & 1:
                if mx[lo] > best:
                    best, cnt = mx[lo], cn[lo]
                elif mx[lo] == best:
                    cnt += cn[lo]
                lo += 1
            if hi & 1:
                hi -= 1
                if mx[hi] > best:
                    best, cnt = mx[hi], cn[hi]
                elif mx[hi] == best:
                    cnt += cn[hi]
            lo //= 2
            hi //= 2
        return best, cnt

    children: list[list[int]] = [[]]
    change: list[tuple[int, int]] = [(0, 0)]
    asked: list[list[int]] = [[]]
    for j, (t, v, p, q) in enumerate(ops):
        if t == 1:
            children[v].append(len(change))
            change.append((p, q))
            children.append([])
            asked.append([])
        else:
            asked[v].append(j)

    res: list[tuple[int, int] | None] = [None] * len(ops)
    old = [0] * len(change)
    stack = [(0, False)]
    while stack:
        save, leaving = stack.pop()
        if leaving:
            if save:
                set_leaf(change[save][0], old[save])
            continue
        if save:
            old[save] = set_leaf(*change[save])
        for j in asked[save]:
            res[j] = query(ops[j][2], ops[j][3])
        stack.append((save, True))
        for c in children[save]:
            stack.append((c, False))
    return res


def rand_range(rng: random.Random, n: int) -> tuple[int, int]:
    t = rng.random()
    if t < 0.1:
        l = rng.randint(1, n)
        return l, l
    if t < 0.15:
        return 1, n
    if t < 0.4:
        ln = rng.randint(1, min(n, 64))
        l = rng.randint(1, n - ln + 1)
        return l, l + ln - 1
    l, r = sorted((rng.randint(1, n), rng.randint(1, n)))
    return l, r


def rand_ops(rng: random.Random, a: list[int], q: int, hi: int, p_update: float,
             pick_save) -> list[Op]:
    """pick_save(rng, saves) chooses the save an operation reads."""
    n = len(a)
    ops: list[Op] = []
    saves = 1
    for j in range(q):
        v = pick_save(rng, saves)
        if rng.random() < p_update and j < q - 1:
            i = rng.randint(1, n)
            x = rng.choice((a[rng.randint(1, n) - 1], hi, rng.randint(1, hi)))
            ops.append((1, v, i, x))
            saves += 1
        else:
            l, r = rand_range(rng, n)
            ops.append((2, v, l, r))
    if all(op[0] == 1 for op in ops):
        ops[-1] = (2, 0, 1, n)
    return ops


def any_save(rng: random.Random, saves: int) -> int:
    return rng.randrange(saves)


def recent_save(rng: random.Random, saves: int) -> int:
    return max(0, saves - 1 - rng.randint(0, 3))


def hand() -> Case:
    a = [3, 1, 3, 2, 4, 4, 1, 2]
    rng = random.Random(20261205 + 401)
    return a, rand_ops(rng, a, 1000, 4, 0.45, any_save)


def single() -> Case:
    a = [MAX_A - 1]
    ops: list[Op] = [(2, 0, 1, 1), (1, 0, 1, MAX_A), (2, 1, 1, 1), (2, 0, 1, 1),
                     (1, 1, 1, MAX_A), (2, 2, 1, 1), (1, 0, 1, 1), (2, 3, 1, 1),
                     (1, 3, 1, MAX_A - 1), (2, 4, 1, 1), (2, 1, 1, 1)]
    return a, ops


def rand_case(seed: int, n: int, q: int, hi: int, p_update: float, pick_save) -> Case:
    rng = random.Random(seed)
    a = [rng.randint(1, hi) for _ in range(n)]
    return a, rand_ops(rng, a, q, hi, p_update, pick_save)


def star(seed: int, n: int, q: int, hi: int) -> Case:
    """Every save is copied from save 0; queries read any save."""
    rng = random.Random(seed)
    a = [rng.randint(1, hi) for _ in range(n)]
    ops: list[Op] = []
    saves = 1
    for _ in range(q):
        if rng.random() < 0.5:
            ops.append((1, 0, rng.randint(1, n), rng.randint(1, hi)))
            saves += 1
        else:
            l, r = rand_range(rng, n)
            ops.append((2, rng.randrange(saves), l, r))
    ops[-1] = (2, 0, 1, n)
    return a, ops


def long_chain(seed: int, n: int, q: int) -> Case:
    """Every other operation extends the newest save; the rest query one of
    the newest saves over a long range. Some powers are raised to 10^6, so
    the maximum of a deep save is often 10^6 held by several slots."""
    rng = random.Random(seed)
    a = [rng.randint(1, MAX_A - 1000) for _ in range(n)]
    ops: list[Op] = []
    saves = 1
    for j in range(q):
        if j % 2 == 0 and j < q - 1:
            x = MAX_A if rng.random() < 0.2 else rng.randint(1, MAX_A)
            ops.append((1, saves - 1, rng.randint(1, n), x))
            saves += 1
        else:
            v = max(0, saves - 1 - rng.randint(0, 200))
            ops.append((2, v, rng.randint(1, n // 4), rng.randint(3 * n // 4, n)))
    return a, ops


def powers_of_two(seed: int, q: int) -> Case:
    rng = random.Random(seed)
    n = (1 << 13) + 1
    a = [rng.randint(1, 50) for _ in range(n)]
    ops: list[Op] = [(2, 0, 1, n), (2, 0, 2, n), (2, 0, 1, 1 << 13), (2, 0, n, n)]
    saves = 1
    while len(ops) < q:
        v = rng.randrange(saves)
        if rng.random() < 0.4:
            ops.append((1, v, rng.choice((1, n, rng.randint(1, n))), rng.randint(1, 50)))
            saves += 1
        else:
            k = rng.randint(0, 13)
            ln = max(1, min(n, (1 << k) + rng.choice((-1, 0, 1))))
            l = rng.randint(1, n - ln + 1)
            ops.append((2, v, l, l + ln - 1))
    return a, ops


def rewrites(seed: int, n: int, q: int) -> Case:
    """Few slots, rewritten again and again, often with the power they hold."""
    rng = random.Random(seed)
    a = [rng.randint(1, 6) for _ in range(n)]
    hot = [rng.randint(1, n) for _ in range(20)]
    ops: list[Op] = []
    saves = 1
    for _ in range(q):
        v = rng.randrange(saves) if rng.random() < 0.5 else saves - 1
        if rng.random() < 0.5:
            i = rng.choice(hot)
            ops.append((1, v, i, rng.choice((a[i - 1], 6, rng.randint(1, 7)))))
            saves += 1
        else:
            l, r = rand_range(rng, n)
            ops.append((2, v, l, r))
    ops[-1] = (2, 0, 1, n)
    return a, ops


def validate(a: list[int], ops: list[Op], cap_n: int, cap_q: int) -> None:
    n = len(a)
    assert 1 <= n <= min(cap_n, MAX_N) and 1 <= len(ops) <= min(cap_q, MAX_Q)
    assert all(1 <= v <= MAX_A for v in a)
    saves = 1
    for t, v, p, q in ops:
        assert 0 <= v < saves
        if t == 1:
            assert 1 <= p <= n and 1 <= q <= MAX_A
            saves += 1
        else:
            assert t == 2 and 1 <= p <= q <= n
    assert any(op[0] == 2 for op in ops)


def encode(a: list[int], ops: list[Op], seed: int) -> list[str]:
    rng = random.Random(seed)
    lines = []
    z = 0
    saves = 1
    for (t, v, p, q), ans in zip(ops, answers(a, ops)):
        top = (ENC_LIMIT - 1 - v) // saves
        mult = 0 if rng.random() < 0.5 else rng.randint(0, top)
        ev, ep, eq = (v + mult * saves) ^ z, p ^ z, q ^ z
        assert 0 <= ev < ENC_LIMIT and 0 <= ep < ENC_LIMIT and 0 <= eq < ENC_LIMIT
        assert (ev ^ z) % saves == v
        lines.append(f"{t} {ev} {ep} {eq}")
        if t == 1:
            saves += 1
        else:
            assert ans is not None
            z = ans[0] + ans[1]
    return lines


def main() -> None:
    out = Path(sys.argv[1])
    cases: list[tuple[Case, int, int]] = []

    # --- subtask 1: N, Q <= 1,000
    cases.append((hand(), 1000, 1000))
    cases.append((single(), 1000, 1000))
    cases.append((rand_case(20261205 + 402, 1000, 1000, 5, 0.5, any_save), 1000, 1000))

    # --- subtask 2: N, Q <= 5,000
    cases.append((rand_case(20261205 + 403, 5000, 5000, MAX_A, 0.5, any_save), 5000, 5000))
    cases.append((star(20261205 + 404, 4000, 5000, 20), 5000, 5000))
    cases.append((rand_case(20261205 + 405, 5000, 5000, 30, 0.5, recent_save), 5000, 5000))

    # --- subtask 3: full
    cases.append((long_chain(20261205 + 406, MAX_N, MAX_Q), MAX_N, MAX_Q))  # slow.cpp must TLE here
    cases.append((rand_case(20261205 + 407, 12_000, 12_000, 30, 0.5, any_save), MAX_N, MAX_Q))
    cases.append((powers_of_two(20261205 + 408, 8_000), MAX_N, MAX_Q))
    cases.append((rewrites(20261205 + 409, 10_000, 10_000), MAX_N, MAX_Q))

    assert len(cases) == 10
    for index, ((a, ops), cap_n, cap_q) in enumerate(cases, start=1):
        validate(a, ops, cap_n, cap_q)
        lines = [f"{len(a)} {len(ops)}", " ".join(map(str, a))] + encode(a, ops, 20261205 + 490 + index)
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
