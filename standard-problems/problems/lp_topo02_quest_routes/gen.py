#!/usr/bin/env python3
"""Testcase generator for lp_topo02_quest_routes.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N <= 15; cases 4-6 N, M <= 2,000; cases 7-10 N, M <= 2 * 10^5.
Every graph is built on hidden positions with edges pointing forward (so it is
acyclic), then relabelled with quest 1 and quest N kept at chosen positions.
Covers N = 1, quest N unreachable (two cases, one with edges into N from
quests 1 cannot reach), diamond chains (2^k routes, counts far past 10^9 + 7,
all-zero rewards = every route ties), layered graphs with many ties, and
(case 7, the largest case) one chain 1 -> ... -> N through all 200,000 quests
with rewards up to 10^6 (total about 10^11, past int) plus one shortcut over a
zero-reward quest (answer count 2), M = 200,000: the O(N^2) slow.cpp must time
out there and a recursive DFS would be 200,000 calls deep. Testcases must fit
the harness's 6 MiB budget, so only case 7 is full size.
"""

import random
import sys
from pathlib import Path

MAX_N = 200_000
MAX_M = 200_000
MAX_R = 10**6

Edge = tuple[int, int]


def relabel(rng: random.Random, n: int, edges: list[Edge], rewards: list[int],
            pos1: int, posn: int) -> tuple[list[int], list[Edge]]:
    """Positions 1..n -> labels, with position pos1 -> quest 1 and posn -> quest n.
    rewards[i] belongs to position i + 1. Returns (rewards by label, edges)."""
    others = list(range(2, n)) if n > 2 else []
    rng.shuffle(others)
    label = [0] * (n + 1)
    it = iter(others)
    for p in range(1, n + 1):
        if p == pos1:
            label[p] = 1
        elif p == posn:
            label[p] = n
        else:
            label[p] = next(it)
    by_label = [0] * (n + 1)
    for p in range(1, n + 1):
        by_label[label[p]] = rewards[p - 1]
    out = [(label[a], label[b]) for a, b in edges]
    rng.shuffle(out)
    return by_label[1:], out


def random_forward(rng: random.Random, n: int, m: int, seen: set[Edge], edges: list[Edge],
                   span: int | None = None) -> None:
    while len(edges) < m:
        a = rng.randint(1, n - 1)
        b = rng.randint(a + 1, n if span is None else min(n, a + span))
        if (a, b) not in seen:
            seen.add((a, b))
            edges.append((a, b))


def backbone(rng: random.Random, n: int, length: int) -> list[Edge]:
    """A forward path 1 -> ... -> n through `length` random middle positions."""
    mids = sorted(rng.sample(range(2, n), length))
    stops = [1] + mids + [n]
    return list(zip(stops, stops[1:]))


def reachable(n: int, edges: list[Edge], start: int) -> list[bool]:
    adj = [[] for _ in range(n + 1)]
    for a, b in edges:
        adj[a].append(b)
    seen = [False] * (n + 1)
    seen[start] = True
    stack = [start]
    while stack:
        u = stack.pop()
        for v in adj[u]:
            if not seen[v]:
                seen[v] = True
                stack.append(v)
    return seen


def cut_target(n: int, edges: list[Edge], start: int, target: int) -> list[Edge]:
    """Drop every edge into `target` from a position `start` can reach."""
    seen = reachable(n, edges, start)
    return [(a, b) for a, b in edges if not (b == target and seen[a])]


def diamonds(k: int) -> tuple[int, list[Edge]]:
    """Position 1, then k diamonds j -> x, j -> y, x -> j', y -> j'."""
    edges: list[Edge] = []
    join = 1
    for _ in range(k):
        x, y, nxt = join + 1, join + 2, join + 3
        edges += [(join, x), (join, y), (x, nxt), (y, nxt)]
        join = nxt
    return join, edges


def layered(rng: random.Random, n: int, width: int, fan: int) -> list[Edge]:
    """Position 1, layers of `width`, position n; each node takes `fan`
    in-edges from the previous layer."""
    layers = [[1]] + [list(range(s, min(s + width, n))) for s in range(2, n, width)] + [[n]]
    edges: list[Edge] = []
    for prev, cur in zip(layers, layers[1:]):
        for v in cur:
            for a in rng.sample(prev, min(fan, len(prev))):
                edges.append((a, v))
    return edges


def validate(n: int, rewards: list[int], edges: list[Edge], cap_n: int, cap_m: int) -> None:
    assert 1 <= n <= cap_n <= MAX_N and 0 <= len(edges) <= cap_m <= MAX_M
    assert len(rewards) == n and all(0 <= r <= MAX_R for r in rewards)
    assert len(set(edges)) == len(edges)
    for a, b in edges:
        assert 1 <= a <= n and 1 <= b <= n and a != b
    # acyclic: Kahn must take every quest
    adj = [[] for _ in range(n + 1)]
    indeg = [0] * (n + 1)
    for a, b in edges:
        adj[a].append(b)
        indeg[b] += 1
    order = [v for v in range(1, n + 1) if indeg[v] == 0]
    for u in order:
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                order.append(v)
    assert len(order) == n


def main() -> None:
    out = Path(sys.argv[1])
    cases: list[tuple[int, list[int], list[Edge], int, int]] = []

    # --- subtask 1: N <= 15
    cases.append((1, [7], [], 15, 105))                                      # 7 1
    rng = random.Random(20261204 + 421)
    n = 15
    edges = [(a, b) for a in range(1, n) for b in range(a + 1, n + 1) if rng.random() < 0.6]
    rewards = [rng.randint(0, 1) for _ in range(n)]
    cases.append((n, *relabel(rng, n, edges, rewards, 1, n), 15, 105))
    rng = random.Random(20261204 + 422)
    n = 12
    edges: list[Edge] = []
    random_forward(rng, n, 25, set(), edges)
    edges = cut_target(n, edges, 2, 11)                                      # quest 1 sits at position 2
    if (1, 11) not in edges:
        edges.append((1, 11))                                                # position 1: before quest 1, unreachable
    rewards = [rng.randint(0, 9) for _ in range(n)]
    cases.append((n, *relabel(rng, n, edges, rewards, 2, 11), 15, 105))      # -1

    # --- subtask 2: N, M <= 2,000
    rng = random.Random(20261204 + 424)
    n, edges = diamonds(499)                                                 # 2^499 routes, all tie
    cases.append((n, *relabel(rng, n, edges, [0] * n, 1, n), 2000, 2000))
    rng = random.Random(20261204 + 425)
    n = 2000
    edges = []
    random_forward(rng, n, 2000, set(), edges, span=300)
    edges = cut_target(n, edges, 1, n)
    rewards = [rng.randint(0, MAX_R) for _ in range(n)]
    cases.append((n, *relabel(rng, n, edges, rewards, 1, n), 2000, 2000))   # -1, edges still enter N
    rng = random.Random(20261204 + 426)
    n = 1000
    edges = layered(rng, n, 4, 2)
    rewards = [rng.randint(1, 2) for _ in range(n)]
    cases.append((n, *relabel(rng, n, edges, rewards, 1, n), 2000, 2000))

    # --- subtask 3: N, M <= 2 * 10^5
    rng = random.Random(20261204 + 427)
    n = MAX_N
    edges = [(i, i + 1) for i in range(1, n)]
    skip = n // 3
    edges.append((skip - 1, skip + 1))                                       # M = 2 * 10^5
    rewards = [rng.randint(0, MAX_R) for _ in range(n)]
    rewards[skip - 1] = 0                                                    # position `skip`: skipping it ties
    cases.append((n, *relabel(rng, n, edges, rewards, 1, n), MAX_N, MAX_M))  # slow.cpp must TLE here
    rng = random.Random(20261204 + 428)
    n, edges = diamonds(10000)
    rewards = [rng.randint(0, MAX_R) for _ in range(n)]
    for j in range(1, n, 3):                                                 # positions j+1, j+2 are a diamond's middles
        if rng.random() < 0.7:
            rewards[j + 1] = rewards[j]                                      # 0-based: middles at j, j+1
    cases.append((n, *relabel(rng, n, edges, rewards, 1, n), MAX_N, MAX_M))
    rng = random.Random(20261204 + 429)
    n = 25000
    edges = backbone(rng, n, 300)
    seen = set(edges)
    random_forward(rng, n, 45000, seen, edges, span=2000)
    rewards = [rng.randint(0, MAX_R) for _ in range(n)]
    cases.append((n, *relabel(rng, n, edges, rewards, 1, n), MAX_N, MAX_M))
    rng = random.Random(20261204 + 430)
    n = 15000
    edges = layered(rng, n, 10, 2)
    rewards = [MAX_R] * n                                                    # every longest route ties
    cases.append((n, *relabel(rng, n, edges, rewards, 1, n), MAX_N, MAX_M))

    assert len(cases) == 10
    for index, (n, rewards, edges, cap_n, cap_m) in enumerate(cases, start=1):
        validate(n, rewards, edges, cap_n, cap_m)
        lines = [f"{n} {len(edges)}", " ".join(map(str, rewards))] + [f"{a} {b}" for a, b in edges]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
