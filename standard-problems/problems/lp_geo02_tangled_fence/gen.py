#!/usr/bin/env python3
"""Testcase generator for lp_geo02_tangled_fence.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N <= 100; cases 4-6 N <= 400; cases 7-10 N <= 2,000.
Shapes:
* spiral: a square spiral (sides 1, 1, 2, 2, 3, 3, ...), turned 45 degrees and
  scaled, so no two non-consecutive pieces ever touch and the whole fence is
  one untangled stretch; the bounding boxes of the pieces overlap a lot.
  Case 7 (the first of the last subtask) is a 2,000-post spiral: the O(N^3)
  slow.cpp must time out there.
* spiral + planted touches: a spiral whose posts are later revisited (a post
  repeated, a post landing inside an earlier piece, a post near the middle of
  an earlier piece), so the answer is a long stretch but not the whole fence.
  Cases 6 and 9 walk these fences backwards, so the touches come first and
  the longest stretch starts late (not at post 1): a solution that only
  looks at stretches starting at post 1 is wrong there.
* collinear: every post on one line. "line_forward" keeps going one way (no
  two non-consecutive pieces meet, the whole fence is untangled, which a
  solution that calls every all-zero orientation a hit gets wrong);
  "line_zigzag" goes back and forth (overlapping pieces). Case 8 (all on one
  line, 2,000 posts) is the slowest case for solution.py: every pair needs the
  full collinear check.
* repeated posts: a fan that keeps returning to the same post.
* near misses at coordinates near 10^9 (case 10): a saw whose tooth tips lie
  below an earlier piece's line by a cross product of exactly 1, 2, ..., which
  a double-based cross product rounds to 0 for the first 63 tips.
* T-shaped touches (a post inside an earlier piece) in the planted spirals and
  the small random walks.
* random walks on small grids (many touches, short stretches) and on the full
  range (few touches).
"""

import random
import sys
from pathlib import Path

C = 10**9
MAX_N = 2000

Pt = tuple[int, int]


def spiral(n: int, scale: int, x0: int, y0: int, turn: bool) -> list[Pt]:
    pts = [(0, 0)]
    dirs = [(1, 0), (0, 1), (-1, 0), (0, -1)]
    k = 0
    while len(pts) < n:
        length = k // 2 + 1
        dx, dy = dirs[k % 4]
        x, y = pts[-1]
        pts.append((x + length * dx, y + length * dy))
        k += 1
    if turn:
        pts = [(u - v, u + v) for u, v in pts]
    return [(x0 + scale * u, y0 + scale * v) for u, v in pts]


def spiral_with_touches(rng: random.Random, n: int, scale: int, extra: int) -> list[Pt]:
    """A spiral of n - extra posts, then `extra` posts that come back inside and meet it."""
    base = spiral(n - extra, scale, 0, 0, True)
    pts = base[:]
    while len(pts) < n:
        r = rng.random()
        k = rng.randrange(len(base) // 2, len(base) - 2)
        a, b = base[k], base[k + 1]
        if r < 0.35:
            target = a                                        # repeat an old post
        elif r < 0.7:
            t = rng.randint(1, 3)                             # a point inside an old piece
            target = (a[0] + (b[0] - a[0]) * t // 4, a[1] + (b[1] - a[1]) * t // 4)
        else:
            target = ((a[0] + b[0]) // 2 + rng.randint(-scale, scale), (a[1] + b[1]) // 2 + rng.randint(-scale, scale))
        if target != pts[-1]:
            pts.append(target)
    return pts


def line_forward(rng: random.Random, n: int, dx: int, dy: int, x0: int, y0: int) -> list[Pt]:
    ts = sorted(rng.sample(range(0, (2 * C) // max(abs(dx), abs(dy), 1)), n))
    return [(x0 + t * dx, y0 + t * dy) for t in ts]


def line_zigzag(rng: random.Random, n: int, dx: int, dy: int, x0: int, y0: int, span: int) -> list[Pt]:
    pts = [(x0, y0)]
    t = 0
    while len(pts) < n:
        nt = rng.randint(0, span)
        if nt != t:
            t = nt
            pts.append((x0 + t * dx, y0 + t * dy))
    return pts


def fan(rng: random.Random, n: int, r: int) -> list[Pt]:
    hub = (rng.randint(-r, r), rng.randint(-r, r))
    pts = [hub]
    while len(pts) < n:
        p = (rng.randint(-r, r), rng.randint(-r, r))
        if p != hub:
            pts += [p, hub]
    return pts[:n]


def walk(rng: random.Random, n: int, r: int) -> list[Pt]:
    pts = [(rng.randint(-r, r), rng.randint(-r, r))]
    while len(pts) < n:
        p = (rng.randint(-r, r), rng.randint(-r, r))
        if p != pts[-1]:
            pts.append(p)
    return pts


def near_miss(k: int) -> list[Pt]:
    """Piece 1 runs from (0, 0) to (C, C - 1). Then a saw: straight down at x = C - t to y = -C,
    and back up to (C - t - 1, C - t - 2), for t = 0 .. k - 1. The tooth tip (C - t, C - t - 1),
    t = 1 .. k, sits below piece 1's line by a cross product of exactly t (the exact value is
    -t): no two non-consecutive pieces meet, so the saw is one untangled stretch. With doubles
    the cross product of the first 63 tips rounds to 0 and they look like they touch piece 1."""
    pts = [(0, 0), (C, C - 1)]
    for t in range(k):
        pts += [(C - t, -C), (C - t - 1, C - t - 2)]
    return pts


def validate(pts: list[Pt], cap: int) -> None:
    assert 2 <= len(pts) <= cap <= MAX_N
    for x, y in pts:
        assert -C <= x <= C and -C <= y <= C, (x, y)
    for a, b in zip(pts, pts[1:]):
        assert a != b


def main() -> None:
    out = Path(sys.argv[1])
    cases: list[tuple[list[Pt], int]] = []

    # --- subtask 1: N <= 100
    rng = random.Random(20261205 + 2001)
    cases.append((walk(rng, 12, 3), 100))
    rng = random.Random(20261205 + 2002)
    cases.append((line_zigzag(rng, 60, 3, -2, -5, 7, 9), 100))                    # all on one line, back and forth
    rng = random.Random(20261205 + 2003)
    cases.append((spiral(97, 5, 0, 0, False) + [(0, 0)] + [(-3, 4)], 100))          # closes back on its first post

    # --- subtask 2: N <= 400
    rng = random.Random(20261205 + 2004)
    cases.append((spiral(400, 2_000_000, -7, 11, True), 400))                      # all safe
    rng = random.Random(20261205 + 2005)
    cases.append((fan(rng, 399, 50), 400))                                         # repeated hub post
    rng = random.Random(20261205 + 2006)
    cases.append((spiral_with_touches(rng, 400, 1000, 30)[::-1], 400))             # touches first

    # --- subtask 3: N <= 2,000
    cases.append((spiral(MAX_N, 1_000_000, 0, 0, True), MAX_N))                    # slow.cpp must time out here
    rng = random.Random(20261205 + 2008)
    cases.append((line_forward(rng, MAX_N, 7, 3, -C, -C // 2 + 1), MAX_N))
    rng = random.Random(20261205 + 2009)
    cases.append((spiral_with_touches(rng, MAX_N, 990_000, 12)[::-1], MAX_N))     # touches first
    rng = random.Random(20261205 + 2010)
    pts = walk(rng, 150, C) + near_miss(200) + walk(rng, 150, C)
    cases.append((pts, MAX_N))

    assert len(cases) == 10
    for index, (pts, cap) in enumerate(cases, start=1):
        validate(pts, cap)
        lines = [str(len(pts))] + [f"{x} {y}" for x, y in pts]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
