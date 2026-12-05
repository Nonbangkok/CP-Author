#!/usr/bin/env python3
"""Testcase generator for lp_eul03_parcel_hub (Parcel Hub).

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N, Q <= 1,000; cases 4-6 N, Q <= 5,000; cases 7-10 N, Q <= 10^5.
The tree is built in a shape, every label (village 1 included) is shuffled,
and the input lists for each village i >= 2 the neighbour p_i on its way to
village 1, so p_i may be larger than i. Shapes: path (bamboo), star, random,
binary, caterpillar and broom. Seen from village 1, questions mix all three
cases: r = u; r strictly below u (often r a child of u, or deep below it, so
the child of u towards r is not r); r outside u's subtree (r above u, r = 1,
or another branch); u = 1 too. Parcel changes sometimes keep the same count.
Every case has at least one question.
Case 7 is the largest path (N = Q = 10^5, recursion 10^5 deep): walking the
tree on every question needs about 10^10 steps and must time out. Case 8 is
the largest star with village 1 at the centre and many questions about the
centre seen from a leaf (the child towards r is found among 10^5 - 1
children, so scanning the children one by one must time out); its parcel
counts are 1..9 to keep the file small and leave room for 4 * 10^4 events.
In case 6 village 1 is a leaf of the star. Parcels
are up to 10^6, so totals need 64 bits. Testcases must fit the harness's 6 MiB
budget, so only cases 7 and 8 have N = 10^5.
"""

import random
import sys
from collections import deque
from pathlib import Path

MAX_N = 100_000
MAX_Q = 100_000
MAX_A = 10**6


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


def make_tree(rng: random.Random, n: int, shape: str, centre_label):
    """p[i] = neighbour of i towards village 1, plus depth and parent seen from village 1."""
    parent = shape_parents(rng, n, shape)
    label = list(range(1, n + 1))
    rng.shuffle(label)
    if centre_label is not None:
        k = label.index(centre_label)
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
    return p, depth, label[0]


def make_case(rng: random.Random, n: int, q: int, shape: str, mix, centre_label, max_a: int = MAX_A):
    p, depth, centre = make_tree(rng, n, shape, centre_label)
    shallow = sorted(range(1, n + 1), key=lambda v: depth[v])[:max(1, min(n, 100))]
    a = [0] + [rng.randint(1, max_a) for _ in range(n)]
    cur = a[:]
    events = []
    p_update, p_same, p_below, p_centre = mix
    for j in range(q):
        t = rng.random()
        if j == q - 1 and not any(e[0] == 2 for e in events):
            t = 1.0
        if t < p_update:
            u = rng.randint(1, n)
            x = cur[u] if rng.random() < 0.1 else rng.randint(1, max_a)
            cur[u] = x
            events.append((1, u, x))
            continue
        t = rng.random()
        if t < p_same:                                     # r = u
            r = u = rng.randint(1, n)
        elif t < p_same + p_below:                         # r strictly below u (seen from 1)
            r = rng.randint(1, n)
            while r == 1 and n > 1:
                r = rng.randint(1, n)
            u = p[r] if r != 1 else 1
            if rng.random() < 0.6:                         # climb further: the child towards r is not r
                for _ in range(rng.randint(1, 40) if rng.random() < 0.7 else rng.randint(1, max(1, depth[r]))):
                    if u == 1:
                        break
                    u = p[u]
            if rng.random() < 0.2:
                u = rng.choice(shallow) if depth[r] > 100 else 1
                if u == r:
                    u = 1
        elif t < p_same + p_below + p_centre:              # about the centre, seen from anywhere
            u = centre
            r = rng.randint(1, n)
        else:                                              # anything: mostly r outside sub(u)
            r, u = rng.randint(1, n), rng.randint(1, n)
            if rng.random() < 0.1:
                r = 1
        events.append((2, r, u))
    return a, p, events


def check(n: int, q: int, a, p, events) -> None:
    assert 1 <= n <= MAX_N and 1 <= q <= MAX_Q and len(events) == q
    assert all(1 <= x <= MAX_A for x in a[1:])
    root = list(range(n + 1))

    def find(x: int) -> int:
        while root[x] != x:
            root[x] = root[root[x]]
            x = root[x]
        return x

    for i in range(2, n + 1):
        assert 1 <= p[i] <= n and p[i] != i
        x, y = find(i), find(p[i])
        assert x != y, "cycle"
        root[x] = y
    assert any(e[0] == 2 for e in events)
    for e in events:
        assert 1 <= e[1] <= n
        assert (1 <= e[2] <= MAX_A) if e[0] == 1 else (1 <= e[2] <= n)


def main() -> None:
    out = Path(sys.argv[1])
    # mix = (share of parcel changes; of the questions: r = u, r below u, u = shape's centre)
    plans = [  # (n, q, shape, mix, label at the shape's centre[, largest parcel count])
        (1, 4, "path", (0.2, 0.5, 0.0, 0.0), None),
        (9, 30, "random", (0.2, 0.1, 0.4, 0.1), None),
        (1000, 1000, "path", (0.15, 0.05, 0.45, 0.0), None),
        (5000, 5000, "path", (0.15, 0.05, 0.45, 0.0), None),
        (5000, 5000, "random", (0.15, 0.05, 0.45, 0.05), None),
        (5000, 5000, "star", (0.15, 0.05, 0.3, 0.4), None),
        (100_000, 100_000, "path", (0.1, 0.05, 0.45, 0.0), None),
        (100_000, 40_000, "star", (0.05, 0.01, 0.04, 0.9), 1, 9),
        (12_000, 12_000, "broom", (0.15, 0.05, 0.45, 0.1), None),
        (12_000, 12_000, "caterpillar", (0.15, 0.05, 0.45, 0.1), None),
    ]
    for index, (n, q, shape, mix, centre_label, *rest) in enumerate(plans, start=1):
        rng = random.Random(20261226 + index)
        a, p, events = make_case(rng, n, q, shape, mix, centre_label, *rest)
        check(n, q, a, p, events)
        lines = [f"{n} {q}", " ".join(map(str, a[1:])), " ".join(map(str, p[2:]))]
        lines += [" ".join(map(str, e)) for e in events]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
