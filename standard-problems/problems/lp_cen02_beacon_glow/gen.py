#!/usr/bin/env python3
"""Testcase generator for lp_cen02_beacon_glow (Beacon Glow).

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N, Q <= 1,000; cases 4-6 N, Q <= 5,000; cases 7-10 N = 10^5.
The tree is built in a shape, every label (post 1 included) is shuffled, and
the input lists for each post i >= 2 the neighbour p_i on its way to post 1,
so p_i may be larger than i. Shapes: path (bamboo), star, random, binary,
caterpillar and broom.
Operations: about 40% light a beacon (in cases 1-7 half of them on a post
that is already lit, which replaces its power, and 15% switch one off, some on
a post that is already off, a no-op; in cases 8-10 a fifth replace and only 2%
switch off, so about 10^4 beacons are lit at once), the rest are questions. Powers are mostly on the scale of the
tree's distances, with some power-1 beacons (they reach only their own post)
and a few of 10^9 (they reach everything, so the keys must be clamped and the
brightness passes int). Questions often hit posts next to recent beacons.
Case 7 is the largest path with post 1 at one end (N = 10^5, 99,999 deep from
post 1, so a recursive DFS from post 1 overflows the 8 MB stack; 60,000
operations): a BFS per question needs about 2.7 * 10^9 steps and must time
out. Case 8 is the largest random tree, case 9 the largest star (centre =
post 1) and case 10 a broom with post 1 at the end of its handle (50,000 deep).
In cases 7-10 the questions add up to about 10^8 lit beacons, so looping over
the lit beacons with an O(1) distance per beacon times out too. Testcases must
fit the harness's 6 MiB budget, so only case 7 has 60,000 operations and cases
8-10 have 35,000.
"""

import random
import sys
from collections import deque
from pathlib import Path

MAX_N = 100_000
MAX_Q = 100_000
MAX_P = 10**9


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


def make_tree(rng: random.Random, n: int, shape: str, root_label):
    """Returns p (p[i] = neighbour of i towards post 1) and the adjacency lists."""
    parent = shape_parents(rng, n, shape)
    label = list(range(1, n + 1))
    rng.shuffle(label)
    if root_label is not None:                 # put post `root_label` at the shape's root
        k = label.index(root_label)
        label[0], label[k] = label[k], label[0]
    adj = [[] for _ in range(n + 1)]
    for i in range(1, n):
        a, b = label[i], label[parent[i]]
        adj[a].append(b)
        adj[b].append(a)
    p = [0] * (n + 1)
    seen = [False] * (n + 1)
    seen[1] = True
    dq = deque([1])
    while dq:
        u = dq.popleft()
        for v in adj[u]:
            if not seen[v]:
                seen[v] = True
                p[v] = u
                dq.append(v)
    return p, adj


def make_ops(rng: random.Random, n: int, q: int, adj, scale: int, huge: float, off: float, again: float):
    power = [0] * (n + 1)
    lit = []                                   # posts that were lit at some point
    recent = 1
    ops = []
    for j in range(q):
        t = rng.random()
        if j == q - 1 and not any(o[0] == 3 for o in ops):
            t = 1.0
        if t < 0.40:                           # light, or replace a lit beacon's power
            if lit and rng.random() < again:
                u = rng.choice(lit)
            else:
                u = rng.randint(1, n)
                lit.append(u)
            r = rng.random()
            if r < huge:
                p = MAX_P
            elif r < huge + 0.1:
                p = 1
            else:
                p = rng.randint(1, scale)
            power[u] = p
            recent = u
            ops.append((1, u, p))
        elif t < 0.40 + off:                   # switch off (no-op if it is off)
            u = rng.choice(lit) if lit and rng.random() < 0.8 else rng.randint(1, n)
            power[u] = 0
            ops.append((2, u))
        else:                                  # question, often near a recent beacon
            if rng.random() < 0.4:
                v = recent
                for _ in range(rng.randint(0, min(scale, 40))):
                    v = rng.choice(adj[v]) if adj[v] else v
            else:
                v = rng.randint(1, n)
            ops.append((3, v))
    return ops


def check(n: int, q: int, p, ops) -> None:
    assert 1 <= n <= MAX_N and 1 <= q <= MAX_Q and len(ops) == q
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
    assert any(o[0] == 3 for o in ops)
    for o in ops:
        assert 1 <= o[1] <= n
        if o[0] == 1:
            assert len(o) == 3 and 1 <= o[2] <= MAX_P
        else:
            assert o[0] in (2, 3) and len(o) == 2


def main() -> None:
    out = Path(sys.argv[1])
    plans = [  # (n, q, shape, power scale, share of 10^9 powers, share of offs,
               #  share of lights on an already lit post, label at the shape's root)
        (8, 14, "random", 4, 0.0, 0.15, 0.5, None),
        (1000, 1000, "path", 300, 0.01, 0.15, 0.5, None),
        (1000, 1000, "random", 12, 0.01, 0.15, 0.5, None),
        (5000, 5000, "binary", 14, 0.005, 0.15, 0.5, 1),
        (5000, 5000, "caterpillar", 60, 0.005, 0.15, 0.5, None),
        (5000, 5000, "star", 3, 0.002, 0.15, 0.5, 1),
        (100_000, 60_000, "path", 30_000, 0.001, 0.15, 0.5, 1),
        (100_000, 35_000, "random", 25, 0.001, 0.02, 0.2, None),
        (100_000, 35_000, "star", 3, 0.001, 0.02, 0.2, 1),
        (100_000, 35_000, "broom", 20_000, 0.001, 0.02, 0.2, 1),
    ]
    for index, (n, q, shape, scale, huge, off, again, root_label) in enumerate(plans, start=1):
        rng = random.Random(20261206 + index)
        p, adj = make_tree(rng, n, shape, root_label)
        ops = make_ops(rng, n, q, adj, scale, huge, off, again)
        check(n, q, p, ops)
        lines = [f"{n} {q}", " ".join(map(str, p[2:]))]
        lines += [" ".join(map(str, o)) for o in ops]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
