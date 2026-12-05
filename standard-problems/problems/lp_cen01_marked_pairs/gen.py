#!/usr/bin/env python3
"""Testcase generator for lp_cen01_marked_pairs (Marked Pairs).

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N <= 1,000; cases 4-6 N <= 5,000; cases 7-10 N = 10^5.
The tree is built in a shape, every label (post 1 included) is shuffled, and
the input lists for each post i >= 2 the neighbour p_i on its way to post 1,
so p_i may be larger than i. Shapes: path (bamboo), star, random, binary,
caterpillar and broom. Marks are a share of random posts, plus in some cases
a few posts on the first third of the longest path, so the forest left after
deleting the marked posts has a long clean piece too.
Case 3 has no marked post (answer 0). Case 7 is the largest path with post
1 at one end, so it is 99,999 deep from post 1 (N = 10^5, K = 40,000, five
marks in its first third, so some pairs at distance K are clean and some are
not): a recursive DFS from post 1 overflows the 8 MB stack, a BFS from
every post needs about 10^10 steps and must time out, and a counter array
cleared up to K at every centroid costs about 4 * 10^9. Case 8 is the
largest random tree with a small K, case 9 the largest star (centre = post
1, K = 2, about half the posts marked, the centre among them) whose answer
is C(99999, 2) = 4,999,850,001, past int, and case 10 a caterpillar where
every post is marked.
"""

import random
import sys
from collections import deque
from pathlib import Path

MAX_N = 100_000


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


def farthest(adj, n: int, src: int):
    dist = [-1] * (n + 1)
    prev = [0] * (n + 1)
    dist[src] = 0
    dq = deque([src])
    last = src
    while dq:
        u = dq.popleft()
        last = u
        for v in adj[u]:
            if dist[v] < 0:
                dist[v] = dist[u] + 1
                prev[v] = u
                dq.append(v)
    return last, prev


def make_marks(rng: random.Random, n: int, adj, share: float, on_path: int) -> str:
    mark = [0] * (n + 1)
    for v in range(1, n + 1):
        if rng.random() < share:
            mark[v] = 1
    if on_path:                                # a few marks on the first third of the longest path
        a, _ = farthest(adj, n, 1)
        b, prev = farthest(adj, n, a)
        path = [b]
        while path[-1] != a:
            path.append(prev[path[-1]])
        head = path[: max(1, len(path) // 3)]  # the far two thirds stay clean
        for v in rng.sample(head, min(on_path, len(head))):
            mark[v] = 1
    return "".join(map(str, mark[1:]))


def check(n: int, k: int, mark: str, p) -> None:
    assert 1 <= n <= MAX_N and 1 <= k <= n
    assert len(mark) == n and set(mark) <= {"0", "1"}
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


def main() -> None:
    out = Path(sys.argv[1])
    plans = [  # (n, k, shape, share of random marks, marks on the longest path, label at the shape's root)
        (10, 3, "random", 0.3, 0, None),
        (1000, 250, "path", 0.0, 3, None),
        (1000, 6, "random", 0.0, 0, None),
        (5000, 9, "binary", 0.05, 0, 1),
        (5000, 40, "caterpillar", 0.1, 2, None),
        (5000, 2500, "broom", 0.002, 2, None),
        (100_000, 40_000, "path", 0.0, 5, 1),
        (100_000, 15, "random", 0.02, 3, None),
        (100_000, 2, "star", 0.5, 0, 1),
        (100_000, 120, "caterpillar", 1.0, 0, None),
    ]
    for index, (n, k, shape, share, on_path, root_label) in enumerate(plans, start=1):
        rng = random.Random(20261205 + index)
        p, adj = make_tree(rng, n, shape, root_label)
        mark = make_marks(rng, n, adj, share, on_path)
        check(n, k, mark, p)
        lines = [f"{n} {k}", mark, " ".join(map(str, p[2:]))]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
