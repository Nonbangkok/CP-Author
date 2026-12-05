#!/usr/bin/env python3
"""Testcase generator for lp_eul02_toll_sums (Toll Sums).

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N, Q <= 1,000; cases 4-6 N, Q <= 5,000; cases 7-10 N, Q <= 10^5.
The tree is built in a shape, every label (town 1 included) is shuffled, and
the input lists for each town i >= 2 the neighbour p_i on its way to town 1,
so p_i may be larger than i and town 1 need not be the centre of a star.
Shapes: path (bamboo), star, random, binary, caterpillar and broom. Questions
mix far-apart towns, u = v, one end an ancestor of the other (seen from town
1) and random pairs; toll changes hit towns that the next questions use, and
sometimes set a town to the toll it has right now. District raises hit
districts near town 1, districts of towns just asked about, and random ones.
Every case has at least one question.
Case 7 is the largest path (N = Q = 10^5, recursion 10^5 deep) with questions
between far-apart towns: climbing one road at a time needs about 5 * 10^9 steps
and must time out. Case 8 is the largest star. Tolls are set up to 10^6 and
raised by up to 1000 at a time, so path sums need 64 bits. Testcases must fit the harness's 6 MiB budget, so only
cases 7 and 8 have N = 10^5.
"""

import random
import sys
from collections import deque
from pathlib import Path

MAX_N = 100_000
MAX_Q = 100_000
MAX_W = 10**6
MAX_RAISE = 1000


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
    """Returns p (p[i] = neighbour of i towards town 1) and the depth from town 1."""
    parent = shape_parents(rng, n, shape)
    label = list(range(1, n + 1))
    rng.shuffle(label)
    if root_label is not None:                 # put town `root_label` at the shape's root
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


def make_case(rng: random.Random, n: int, q: int, shape: str, far: float, root_label):
    p, depth = make_tree(rng, n, shape, root_label)
    by_depth = sorted(range(1, n + 1), key=lambda v: depth[v])
    top = by_depth[:max(1, n // 10)]
    bottom = by_depth[-max(1, n // 10):]
    kids = [[] for _ in range(n + 1)]
    for v in range(2, n + 1):
        kids[p[v]].append(v)
    tin = [0] * (n + 1)                        # DFS order from town 1, so a district is [tin, tout]
    tout = [0] * (n + 1)
    order = []
    stack = [1]
    while stack:
        y = stack.pop()
        order.append(y)
        tin[y] = len(order)
        stack.extend(kids[y])
    size = [1] * (n + 1)
    for y in reversed(order[1:]):
        size[p[y]] += size[y]
    for y in range(1, n + 1):
        tout[y] = tin[y] + size[y] - 1
    fen = [0] * (n + 1)                        # raises that hit each town, range add / point query

    def raised(y: int) -> int:
        i, s = tin[y], 0
        while i:
            s += fen[i]
            i &= i - 1
        return s

    w = [0] + [rng.randint(1, MAX_W) for _ in range(n)]
    cur = w[:]                                 # toll at the last set (or the start)
    snap = [0] * (n + 1)                       # raised(u) at that moment
    events = []
    recent = []
    for j in range(q):
        t = rng.random()
        if j == q - 1 and not any(e[0] == 2 for e in events):
            t = 1.0
        if t < 0.1:                            # set a toll (sometimes to its current value)
            u = rng.choice(recent) if recent and rng.random() < 0.5 else rng.randint(1, n)
            now = cur[u] + raised(u) - snap[u]  # the toll u has right now
            x = now if rng.random() < 0.1 and now <= MAX_W else rng.randint(1, MAX_W)
            cur[u], snap[u] = x, raised(u)
            events.append((1, u, x))
            continue
        if t < 0.2:                            # raise a district: often near town 1, often one just asked about
            r = rng.random()
            if r < 0.3:
                u = rng.choice(top)
            elif r < 0.6 and recent:
                u = rng.choice(recent)
            else:
                u = rng.randint(1, n)
            x = rng.randint(1, MAX_RAISE)
            i = tin[u]                         # R += x on the district [tin[u], tout[u]]
            while i <= n:
                fen[i] += x
                i += i & -i
            i = tout[u] + 1
            while i <= n:
                fen[i] -= x
                i += i & -i
            events.append((3, u, x))
            continue
        r = rng.random()
        if r < far:                            # far apart: deep end and shallow / other deep end
            u = rng.choice(bottom)
            v = rng.choice(top) if rng.random() < 0.5 else rng.choice(bottom)
        elif r < far + 0.05:
            u = v = rng.randint(1, n)
        elif r < far + 0.15:                   # v on the way from u to town 1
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
        events.append((2, u, v))
    return w, p, events


def check(n: int, q: int, w, p, events) -> None:
    assert 1 <= n <= MAX_N and 1 <= q <= MAX_Q and len(events) == q
    assert all(1 <= x <= MAX_W for x in w[1:])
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
            assert 1 <= e[2] <= MAX_W
        elif e[0] == 3:
            assert 1 <= e[2] <= MAX_RAISE
        else:
            assert e[0] == 2 and 1 <= e[2] <= n


def main() -> None:
    out = Path(sys.argv[1])
    plans = [  # (n, q, shape, share of far-apart questions, label at the shape's root)
        (1, 4, "path", 0.0, None), (9, 25, "random", 0.3, None), (1000, 1000, "path", 0.6, None),
        (5000, 5000, "path", 0.6, None), (5000, 5000, "random", 0.4, None), (5000, 5000, "star", 0.3, None),
        (100_000, 100_000, "path", 0.8, None), (100_000, 15_000, "star", 0.3, 1),
        (12_000, 12_000, "broom", 0.5, None), (12_000, 12_000, "binary", 0.4, 1),
    ]
    for index, (n, q, shape, far, root_label) in enumerate(plans, start=1):
        rng = random.Random(20261216 + index)
        w, p, events = make_case(rng, n, q, shape, far, root_label)
        check(n, q, w, p, events)
        lines = [f"{n} {q}", " ".join(map(str, w[1:])), " ".join(map(str, p[2:]))]
        lines += [" ".join(map(str, e)) for e in events]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
