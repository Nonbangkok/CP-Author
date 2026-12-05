#!/usr/bin/env python3
"""Testcase generator for lp_hld02_irrigation (Irrigation).

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N, Q <= 1,000; cases 4-6 N, Q <= 5,000; cases 7-10 N up to 10^5.
The tree is built in a shape, every label (field 1 included) is shuffled, and
the input lists for each field i >= 2 the neighbour p_i on its way to field 1,
so p_i may be larger than i. Shapes: path (bamboo), star, random, binary,
caterpillar and broom. Path operations mix far-apart fields, u = v, one end on
the other's way to field 1 (in both directions, so the meeting point is
sometimes u and sometimes v) and random pairs; d is 0 in some of them and x is
0 in some. Zone waterings hit zones near field 1, zones of fields just used,
and random ones. Every case has at least one question.
Case 7 is the largest path with field 1 at one end (N = 10^5, so a DFS from
field 1 is 99,999 deep and a recursive one overflows the 8 MB stack; 70,000
operations)
with operations between far-apart fields, so walking the canals one at a time
needs billions of steps and must time out; its x and d are near their maxima,
so its answers reach about 10^17. Case 8 is the largest random tree, case 9
the largest star (centre = field 1) and case 10 a binary tree, whose paths
cross the most light edges. Testcases must fit the harness's 6 MiB budget, so
only case 7 has many operations.

Overflow: one operation adds at most MAX_X + (N - 1) * MAX_D to a field, so
after Q operations a field holds at most Q * (MAX_X + (N - 1) * MAX_D) and a
path of at most N fields sums to at most N times that. check() asserts this
worst case stays below the bounds the statement promises (1.01 * 10^8 per
event and field, 1.01 * 10^18 per answer), which are below 2^63.
"""

import random
import sys
from collections import deque
from pathlib import Path

MAX_N = 100_000
MAX_Q = 100_000
MAX_X = 10**6
MAX_D = 1000
PER_OP_BOUND = 101 * 10**6        # the statement: one event adds less than 1.01 * 10^8 to a field
ANSWER_BOUND = 101 * 10**16       # the statement: every answer is below 1.01 * 10^18


def shape_parents(rng: random.Random, n: int, shape: str) -> list[int]:
    """parent[i] for vertices 0..n-1 before relabelling; vertex 0 is the shape's root."""
    parent = [-1] * n
    for i in range(1, n):
        if shape == "random":
            parent[i] = rng.randrange(max(0, i - 50), i) if rng.random() < 0.5 else rng.randrange(i)
        elif shape == "path":
            parent[i] = i - 1
        elif shape == "star":
            parent[i] = 0
        elif shape == "binary":
            parent[i] = (i - 1) // 2
        elif shape == "caterpillar":
            spine = max(1, n // 3)
            parent[i] = i - 1 if i < spine else rng.randrange(spine)
        elif shape == "broom":
            handle = max(1, n // 2)
            parent[i] = i - 1 if i < handle else handle - 1
        else:
            raise ValueError(shape)
    return parent


def make_tree(rng: random.Random, n: int, shape: str, root_label: int | None):
    """Returns p (p[i] = neighbour of i towards field 1) and the depth from field 1."""
    parent = shape_parents(rng, n, shape)
    label = list(range(1, n + 1))
    rng.shuffle(label)
    if root_label is not None:                 # put field `root_label` at the shape's root
        k = label.index(root_label)
        label[0], label[k] = label[k], label[0]
    adj = [[] for _ in range(n + 1)]
    for i in range(1, n):
        a, b = label[i], label[parent[i]]
        adj[a].append(b)
        adj[b].append(a)
    p = [0] * (n + 1)
    depth = [0] * (n + 1)
    seen = [False] * (n + 1)
    seen[1] = True
    dq = deque([1])
    while dq:
        u = dq.popleft()
        for v in adj[u]:
            if not seen[v]:
                seen[v] = True
                p[v] = u
                depth[v] = depth[u] + 1
                dq.append(v)
    return p, depth


def pick_pair(rng: random.Random, n: int, p, top, bottom, far: float):
    r = rng.random()
    if r < far:                                # far apart: deep end and shallow / other deep end
        u = rng.choice(bottom)
        v = rng.choice(top) if rng.random() < 0.5 else rng.choice(bottom)
    elif r < far + 0.05:
        u = v = rng.randint(1, n)
    elif r < far + 0.2:                        # v on the way from u to field 1
        u = v = rng.randint(1, n)
        for _ in range(rng.randint(1, 30)):
            if v == 1:
                break
            v = p[v]
    else:
        u, v = rng.randint(1, n), rng.randint(1, n)
    if rng.random() < 0.5:
        u, v = v, u
    return u, v


def make_case(rng: random.Random, n: int, q: int, shape: str, far: float, xmax: int, dmax: int, root_label):
    p, depth = make_tree(rng, n, shape, root_label)
    by_depth = sorted(range(1, n + 1), key=lambda v: depth[v])
    top = by_depth[:max(1, n // 10)]
    bottom = by_depth[-max(1, n // 10):]
    events = []
    recent = []
    for j in range(q):
        t = rng.random()
        if j == q - 1 and not any(e[0] == 3 for e in events):
            t = 1.0
        if t < 0.35:                           # water a path with x, x + d, ...
            if recent and rng.random() < 0.3:
                u, v = recent if rng.random() < 0.5 else recent[::-1]
            else:
                u, v = pick_pair(rng, n, p, top, bottom, far)
            r = rng.random()
            x = 0 if r < 0.05 else rng.randint(max(0, xmax - xmax // 10), xmax) if r < 0.5 else rng.randint(0, xmax)
            r = rng.random()
            d = 0 if r < 0.15 else rng.randint(max(0, dmax - dmax // 10), dmax) if r < 0.6 else rng.randint(0, dmax)
            events.append((1, u, v, x, d))
            continue
        if t < 0.5:                            # water a zone
            r = rng.random()
            if r < 0.3:
                u = rng.choice(top)
            elif r < 0.6 and recent:
                u = rng.choice(recent)
            else:
                u = rng.randint(1, n)
            events.append((2, u, rng.randint(0, xmax)))
            continue
        u, v = pick_pair(rng, n, p, top, bottom, far)
        recent = [u, v]
        events.append((3, u, v))
    return p, events


def check(n: int, q: int, p, events) -> None:
    assert 1 <= n <= MAX_N and 1 <= q <= MAX_Q and len(events) == q
    # the worst case over all inputs with these maxima, not just this one
    assert MAX_X + (MAX_N - 1) * MAX_D < PER_OP_BOUND
    assert MAX_N * MAX_Q * PER_OP_BOUND <= ANSWER_BOUND < 2**63
    root = list(range(n + 1))

    def find(x: int) -> int:
        while root[x] != x:
            root[x] = root[root[x]]
            x = root[x]
        return x

    for i in range(2, n + 1):
        assert 1 <= p[i] <= n and p[i] != i
        a, b = find(i), find(p[i])
        assert a != b, "cycle"
        root[a] = b
    assert any(e[0] == 3 for e in events)
    for e in events:
        assert 1 <= e[1] <= n
        if e[0] == 1:
            assert len(e) == 5 and 1 <= e[2] <= n and 0 <= e[3] <= MAX_X and 0 <= e[4] <= MAX_D
        elif e[0] == 2:
            assert len(e) == 3 and 0 <= e[2] <= MAX_X
        else:
            assert e[0] == 3 and len(e) == 3 and 1 <= e[2] <= n


def main() -> None:
    out = Path(sys.argv[1])
    plans = [  # (n, q, shape, share of far-apart pairs, max x, max d, label at the shape's root)
        (1, 5, "path", 0.0, 9, 9, None), (9, 25, "random", 0.3, 9, 5, None),
        (1000, 1000, "path", 0.6, MAX_X, MAX_D, None),
        (5000, 5000, "path", 0.6, MAX_X, MAX_D, None), (5000, 5000, "caterpillar", 0.4, 1000, 100, None),
        (5000, 5000, "binary", 0.5, MAX_X, MAX_D, 1),
        (100_000, 70_000, "path", 0.8, MAX_X, MAX_D, 1), (100_000, 20_000, "random", 0.4, MAX_X, MAX_D, None),
        (100_000, 20_000, "star", 0.3, MAX_X, MAX_D, 1), (40_000, 20_000, "binary", 0.5, 1000, 100, 1),
    ]
    for index, (n, q, shape, far, xmax, dmax, root_label) in enumerate(plans, start=1):
        rng = random.Random(20261241 + index)
        p, events = make_case(rng, n, q, shape, far, xmax, dmax, root_label)
        check(n, q, p, events)
        lines = [f"{n} {q}", " ".join(map(str, p[2:]))]
        lines += [" ".join(map(str, e)) for e in events]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
