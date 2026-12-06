#!/usr/bin/env python3
"""Testcase generator for lp_eul01_lit_rooms (Lit Rooms).

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N, Q <= 1,000; cases 4-6 N, Q <= 5,000; cases 7-10 N, Q <= 10^5.
Room 1 is the entrance (the root); the other labels are shuffled, so a parent
may have a larger number than its child. Shapes: path (bamboo), star, random,
binary, caterpillar and broom (a long corridor ending in many leaves). Events
mix power changes (sometimes on a switched-off lamp, sometimes to the same
power), switches (a lamp switched several times) and questions, a good share
about rooms near the entrance. Every case has at least one question.
Case 7 is the largest path (N = Q = 10^5, recursion 10^5 deep) with questions
near the entrance: walking the subtree on every question needs about 5 * 10^9
steps and must time out. Case 8 is the largest star. Power is up to 10^6, so
the sums need 64 bits. Testcases must fit the harness's 6 MiB budget, so only
cases 7 and 8 have N = 10^5.
"""

import random
import sys
from pathlib import Path

MAX_N = 100_000
MAX_Q = 100_000
MAX_W = 10**6


def shape_parents(rng: random.Random, n: int, shape: str) -> list[int]:
    """parent[i] for vertices 0..n-1 before relabelling; vertex 0 is the root."""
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


def make_case(rng: random.Random, n: int, q: int, shape: str, near_root: float):
    parent = shape_parents(rng, n, shape)
    label = [1] + rng.sample(range(2, n + 1), n - 1)
    par = [0] * (n + 1)
    depth = [0] * (n + 1)
    for i in range(1, n):
        par[label[i]] = label[parent[i]]
    for i in range(1, n):                       # parent index < i in every shape
        depth[label[i]] = depth[label[parent[i]]] + 1
    shallow = sorted(range(1, n + 1), key=lambda v: depth[v])[:max(1, min(n, 50))]
    w = [0] + [rng.randint(1, MAX_W) for _ in range(n)]
    cur = w[:]
    switched = []
    events = []
    for j in range(q):
        t = rng.random()
        if j == q - 1 and not any(e[0] == 3 for e in events):
            t = 1.0                              # make sure there is a question
        if t < 0.15:
            u = rng.randint(1, n)
            x = cur[u] if rng.random() < 0.1 else rng.randint(1, MAX_W)
            cur[u] = x
            events.append((1, u, x))
        elif t < 0.35:
            u = rng.choice(switched) if switched and rng.random() < 0.3 else rng.randint(1, n)
            switched.append(u)
            events.append((2, u))
        else:
            u = rng.choice(shallow) if rng.random() < near_root else rng.randint(1, n)
            events.append((3, u))
    return w, par, events


def check(n: int, q: int, w, par, events) -> None:
    assert 1 <= n <= MAX_N and 1 <= q <= MAX_Q and len(events) == q
    assert all(1 <= x <= MAX_W for x in w[1:])
    for v in range(2, n + 1):                   # every room reaches the entrance
        assert 1 <= par[v] <= n and par[v] != v
    seen = [0] * (n + 1)
    seen[1] = 2
    for v in range(2, n + 1):
        path = []
        x = v
        while seen[x] == 0:
            seen[x] = 1
            path.append(x)
            x = par[x]
        assert seen[x] == 2, "cycle"
        for y in path:
            seen[y] = 2
    assert any(e[0] == 3 for e in events)
    for e in events:
        assert 1 <= e[1] <= n
        if e[0] == 1:
            assert 1 <= e[2] <= MAX_W


def main() -> None:
    out = Path(sys.argv[1])
    plans = [  # (n, q, shape, share of questions near the entrance)
        (1, 4, "path", 0.0), (9, 25, "random", 0.3), (1000, 1000, "path", 0.5),
        (5000, 5000, "path", 0.5), (5000, 5000, "random", 0.3), (5000, 5000, "star", 0.3),
        (100_000, 100_000, "path", 0.9), (100_000, 30_000, "star", 0.3),
        (15_000, 15_000, "broom", 0.4), (15_000, 15_000, "caterpillar", 0.3),
    ]
    for index, (n, q, shape, near) in enumerate(plans, start=1):
        rng = random.Random(20261206 + index)
        w, par, events = make_case(rng, n, q, shape, near)
        check(n, q, w, par, events)
        lines = [f"{n} {q}", " ".join(map(str, w[1:])), " ".join(map(str, par[2:]))]
        lines += [" ".join(map(str, e)) for e in events]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
