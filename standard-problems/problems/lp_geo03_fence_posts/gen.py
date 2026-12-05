#!/usr/bin/env python3
"""Testcase generator for lp_geo03_fence_posts.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N, M <= 300; cases 4-6 N, M <= 5,000; cases 7-10 N, M <= 10^5.
Every subtask has posts in the middle of straight parts of the rope (they are
not corners), repeated posts, and sheep standing exactly on the rope, on its
corners and on the straight lines of its sides just past a corner (outside).
Special shapes:
* all posts in one place (case 1: one corner, area 0) and all posts on one
  line (cases 2, 4 and 9: two corners, area 0, nobody inside). Case 2's line
  is vertical (x = 4), so a check that only compares x with the ends of the
  segment calls every sheep on x = 4 "on the rope"; case 4's line is
  horizontal (y = -7), which catches the same mistake with y; case 9's line
  is slanted;
* a grid block (case 5): every post on the border of a rectangle is on the
  rope but only the four corners count;
* a parabola y = x^2 (case 7: every post is a corner, the top side is one
  long straight edge with many lattice points; case 6: extra posts below it
  cut part of it off). Case 7 (the first of the
  last subtask) has 60,001 corners and 10^5 sheep: building the rope by gift
  wrapping (slow.cpp) or testing every sheep against every side times out;
* coordinates at +-10^9 (case 10): twice the area is 8 * 10^18, cross
  products reach 8 * 10^18 as well, both still inside long long.
Only case 7 (10^5 sheep) and case 8 (10^5 posts) reach the limits, to stay
inside the harness's 6 MiB testcase budget.
"""

import math
import random
import sys
from pathlib import Path

C = 10**9
MAX_N = 100_000
MAX_M = 100_000

Pt = tuple[int, int]


def cross(o: Pt, a: Pt, b: Pt) -> int:
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def hull(points: list[Pt]) -> list[Pt]:
    pts = sorted(set(points))
    if len(pts) == 1:
        return pts
    lower: list[Pt] = []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper: list[Pt] = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def boundary_sheep(rng: random.Random, h: list[Pt], k: int) -> list[Pt]:
    """Sheep on the rope (corners and lattice points inside sides) and just past a corner along a side."""
    out = []
    n = len(h)
    for _ in range(k):
        i = rng.randrange(n)
        a, b = h[i], h[(i + 1) % n]
        dx, dy = b[0] - a[0], b[1] - a[1]
        g = math.gcd(dx, dy)
        r = rng.random()
        if g == 0 or r < 0.3:
            out.append(a)
        elif r < 0.75:
            t = rng.randint(0, g)
            out.append((a[0] + dx // g * t, a[1] + dy // g * t))
        else:                                                     # on the side's line, past b (outside)
            t = rng.randint(1, 3)
            p = (b[0] + dx // g * t, b[1] + dy // g * t)
            if -C <= p[0] <= C and -C <= p[1] <= C:
                out.append(p)
    return out


def box(rng: random.Random, k: int, x0: int, x1: int, y0: int, y1: int) -> list[Pt]:
    return [(rng.randint(x0, x1), rng.randint(y0, y1)) for _ in range(k)]


def disk(rng: random.Random, k: int, r: int) -> list[Pt]:
    out = []
    while len(out) < k:
        x, y = rng.randint(-r, r), rng.randint(-r, r)
        if x * x + y * y <= r * r:
            out.append((x, y))
    return out


def sheep_for(rng: random.Random, posts: list[Pt], m: int, pad: int) -> list[Pt]:
    h = hull(posts)
    xs = [p[0] for p in posts]
    ys = [p[1] for p in posts]
    x0, x1 = max(-C, min(xs) - pad), min(C, max(xs) + pad)
    y0, y1 = max(-C, min(ys) - pad), min(C, max(ys) + pad)
    out = boundary_sheep(rng, h, m // 4)
    out += [rng.choice(posts) for _ in range(m // 8)]             # sheep at a post (often inside)
    out += box(rng, m - len(out), x0, x1, y0, y1)
    rng.shuffle(out)
    return out[:m]


def validate(posts: list[Pt], sheep: list[Pt], cap_n: int, cap_m: int) -> None:
    assert 1 <= len(posts) <= cap_n <= MAX_N, len(posts)
    assert 1 <= len(sheep) <= cap_m <= MAX_M, len(sheep)
    for x, y in posts + sheep:
        assert -C <= x <= C and -C <= y <= C, (x, y)


def main() -> None:
    out = Path(sys.argv[1])
    cases: list[tuple[list[Pt], list[Pt], int, int]] = []

    # --- subtask 1: N, M <= 300
    rng = random.Random(20261205 + 3001)
    posts = [(4, -2)] * 7
    cases.append((posts, [(4, -2), (4, -1), (0, 0), (4, -2), (-4, 2)], 300, 300))   # one corner, area 0
    rng = random.Random(20261205 + 3002)
    posts = [(4, 3 * t - 5) for t in (rng.randint(-40, 40) for _ in range(200))]
    sheep = [(4, 3 * t - 5) for t in range(-45, 46)] + box(rng, 150, -10, 18, -140, 130)
    cases.append((posts, sheep, 300, 300))                                           # all on one vertical line
    rng = random.Random(20261205 + 3003)
    posts = box(rng, 300, -6, 6, -6, 6) + [(0, 0)] * 5
    posts = posts[:300]
    cases.append((posts, sheep_for(rng, posts, 300, 3), 300, 300))

    # --- subtask 2: N, M <= 5,000
    rng = random.Random(20261205 + 3004)
    posts = [(rng.randint(-10**6, 10**6), -7) for _ in range(5000)]
    sheep = [(rng.randint(-10**6 - 50, 10**6 + 50), -7) for _ in range(2500)]
    sheep += [(rng.randint(-10**6, 10**6), -7 + rng.choice([-1, 1])) for _ in range(1500)]
    sheep += [(x, -7) for x in (min(p[0] for p in posts), max(p[0] for p in posts))]
    sheep += [(rng.randint(-10**6, 10**6), -7) for _ in range(998)]
    cases.append((posts, sheep, 5000, 5000))                                         # all on one horizontal line
    rng = random.Random(20261205 + 3005)
    grid = [(x, y) for x in range(-30, 31, 3) for y in range(-20, 21, 2)]            # a block of posts
    posts = grid + [rng.choice(grid) for _ in range(5000 - len(grid))]                # every post repeated
    cases.append((posts, sheep_for(rng, posts, 5000, 4), 5000, 5000))
    rng = random.Random(20261205 + 3006)
    posts = [(x + 777, x * x - 3_000_000) for x in range(-1500, 1501)]
    posts += [(rng.randint(-700, 2200), rng.randint(-2_000_000, 0)) for _ in range(1999)]
    rng.shuffle(posts)
    cases.append((posts, sheep_for(rng, posts, 5000, 1000), 5000, 5000))

    # --- subtask 3: N, M <= 10^5
    rng = random.Random(20261205 + 3007)
    posts = [(x - 12_345, x * x) for x in range(-30_000, 30_001)]                    # 60,001 corners
    rng.shuffle(posts)
    sheep = boundary_sheep(rng, hull(posts), 30_000)
    sheep += [(rng.randint(-42_345, 17_655), rng.randint(-10**6, 9 * 10**8)) for _ in range(MAX_M - len(sheep))]
    rng.shuffle(sheep)
    cases.append((posts, sheep, MAX_N, MAX_M))                                       # slow.cpp must time out here
    rng = random.Random(20261205 + 3008)
    posts = disk(rng, MAX_N - 400, 10**6) + [(rng.randint(-10**6, 10**6), 0) for _ in range(400)]
    cases.append((posts, sheep_for(rng, posts, 20_000, 10**5), MAX_N, MAX_M))
    rng = random.Random(20261205 + 3009)
    posts = [(7 * t, -11 * t + 5) for t in (rng.randint(-50_000, 50_000) for _ in range(20_000))]
    sheep = [(7 * t, -11 * t + 5) for t in (rng.randint(-60_000, 60_000) for _ in range(5_000))]
    sheep += [(7 * t + rng.choice([-1, 1]), -11 * t + 5) for t in (rng.randint(-50_000, 50_000) for _ in range(5_000))]
    cases.append((posts, sheep, MAX_N, MAX_M))                                       # all on one line
    rng = random.Random(20261205 + 3010)
    corners = [(-C, -C), (C, -C), (C, C), (-C, C)]
    posts = corners * 3 + [(rng.randint(-C, C), rng.choice([-C, C])) for _ in range(3000)]
    posts += [(rng.choice([-C, C]), rng.randint(-C, C)) for _ in range(3000)] + box(rng, 4000, -C, C, -C, C)
    rng.shuffle(posts)
    sheep = corners + [(0, 0), (C, 0), (0, -C)] + box(rng, 9993, -C, C, -C, C)
    cases.append((posts, sheep, MAX_N, MAX_M))

    assert len(cases) == 10
    for index, (posts, sheep, cap_n, cap_m) in enumerate(cases, start=1):
        validate(posts, sheep, cap_n, cap_m)
        lines = [f"{len(posts)} {len(sheep)}"] + [f"{x} {y}" for x, y in posts] + [f"{x} {y}" for x, y in sheep]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
