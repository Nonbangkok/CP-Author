#!/usr/bin/env python3
"""Testcase generator for lp_hld01_watchtowers (Watchtowers).

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N, Q <= 1,000; cases 4-6 N, Q <= 5,000; cases 7-10 N up to 10^5.
The tree is built in a shape, every label (tower 1 included) is shuffled, and
the input lists for each tower i >= 2 the neighbour p_i on its way to tower 1,
so p_i may be larger than i. Shapes: path (bamboo), star, random, binary,
caterpillar and broom. Questions mix far-apart towers, u = v, one end on the
other's way to tower 1, and random pairs. Height changes hit towers the next
questions use; many of them copy the tallest height seen recently, so ties
(count > 1) are common, and some set a tower to the height it already has.
Case 7 is the largest path with tower 1 at one end (N = 10^5, so a DFS from
tower 1 is 99,999 deep and a recursive one overflows the 8 MB stack; 60,000
operations)
with questions between far-apart towers: climbing one trail at a time needs
about 3 * 10^9 steps and must time out. Case 8 is the largest random tree,
case 9 the largest star (centre = tower 1) and case 10 a binary tree, whose
paths cross the most light edges. Testcases must fit the harness's 6 MiB
budget, so only case 7 has many operations and cases 8-10 have fewer.
"""

import random
import sys
from collections import deque
from pathlib import Path

MAX_N = 100_000
MAX_Q = 100_000
MAX_H = 10**6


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
    """Returns p (p[i] = neighbour of i towards tower 1) and the depth from tower 1."""
    parent = shape_parents(rng, n, shape)
    label = list(range(1, n + 1))
    rng.shuffle(label)
    if root_label is not None:                 # put tower `root_label` at the shape's root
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


def make_case(rng: random.Random, n: int, q: int, shape: str, far: float, hmax: int, root_label):
    p, depth = make_tree(rng, n, shape, root_label)
    by_depth = sorted(range(1, n + 1), key=lambda v: depth[v])
    top = by_depth[:max(1, n // 10)]
    bottom = by_depth[-max(1, n // 10):]
    h = [0] + [rng.randint(1, hmax) for _ in range(n)]
    events = []
    recent = []
    tall = hmax
    for j in range(q):
        t = rng.random()
        if j == q - 1 and not any(e[0] == 2 for e in events):
            t = 1.0
        if t < 0.15:                           # change a height
            u = rng.choice(recent) if recent and rng.random() < 0.6 else rng.randint(1, n)
            r = rng.random()
            if r < 0.4:
                x = tall                       # copy a tall height: ties
            elif r < 0.5:
                x = h[u]                       # the height it already has
            else:
                x = rng.randint(1, hmax)
            h[u] = x
            events.append((1, u, x))
            continue
        r = rng.random()
        if r < far:                            # far apart: deep end and shallow / other deep end
            u = rng.choice(bottom)
            v = rng.choice(top) if rng.random() < 0.5 else rng.choice(bottom)
        elif r < far + 0.05:
            u = v = rng.randint(1, n)
        elif r < far + 0.15:                   # v on the way from u to tower 1
            u = v = rng.randint(1, n)
            for _ in range(rng.randint(1, 30)):
                if v == 1:
                    break
                v = p[v]
        else:
            u, v = rng.randint(1, n), rng.randint(1, n)
        if rng.random() < 0.5:
            u, v = v, u
        recent = [u, v]
        tall = max(h[u], h[v], rng.randint(1, hmax)) if rng.random() < 0.5 else tall
        events.append((2, u, v))
    return h, p, events


def check(n: int, q: int, h, p, events) -> None:
    assert 1 <= n <= MAX_N and 1 <= q <= MAX_Q and len(events) == q
    assert all(1 <= x <= MAX_H for x in h[1:])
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
    assert any(e[0] == 2 for e in events)
    for e in events:
        assert 1 <= e[1] <= n
        if e[0] == 1:
            assert 1 <= e[2] <= MAX_H
        else:
            assert e[0] == 2 and 1 <= e[2] <= n


def main() -> None:
    out = Path(sys.argv[1])
    plans = [  # (n, q, shape, share of far-apart questions, max height, label at the shape's root)
        (1, 4, "path", 0.0, 10, None), (9, 25, "random", 0.3, 4, None), (1000, 1000, "path", 0.6, 1000, None),
        (5000, 5000, "path", 0.6, 50, None), (5000, 5000, "random", 0.4, MAX_H, None),
        (5000, 5000, "binary", 0.5, 20, 1),
        (100_000, 60_000, "path", 0.8, 300, 1), (100_000, 20_000, "random", 0.4, MAX_H, None),
        (100_000, 15_000, "star", 0.3, 30, 1), (40_000, 20_000, "binary", 0.5, 100, 1),
    ]
    for index, (n, q, shape, far, hmax, root_label) in enumerate(plans, start=1):
        rng = random.Random(20261231 + index)
        h, p, events = make_case(rng, n, q, shape, far, hmax, root_label)
        check(n, q, h, p, events)
        lines = [f"{n} {q}", " ".join(map(str, h[1:])), " ".join(map(str, p[2:]))]
        lines += [" ".join(map(str, e)) for e in events]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
