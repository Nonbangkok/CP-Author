#!/usr/bin/env python3
"""Testcase generator for lp_geo01_plot_survey.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 every plot is a triangle; cases 4-6 every plot is convex with no
three consecutive corners on one line; cases 7-10 any simple polygon.
Every subtask lists plots in both directions. Shapes in the last subtask:
star-shaped plots (corners sorted by exact angle around a centre), x-monotone
zigzag plots with long thin teeth (about half the corners turn the "wrong"
way, so the turn at one corner says nothing about the direction of the walk), comb
plots with extra corners in the middle of straight edges (three consecutive
corners on one line), and one zigzag plot of 200,000 corners (case 7, the
only full-size case, to stay inside the harness's 6 MiB testcase budget; about
100,000 of its corners are reflex). In cases 8 and 10 some stars and zigzags
also get extra corners in the middle of random edges, so 180-degree corners
sit right next to reflex ones and must not be counted.
Every plot is checked: corners distinct, coordinates in range, area > 0, and
plots of up to 400 corners are checked for self-intersection exactly.
Triangles and convex plots (subtasks 1-2) have no reflex corner, checked. Every
case of the last subtask has reflex corners, in plots walked both ways when it
has more than one plot, and cases 8-10 also have 180-degree corners, checked.
"""

import random
import sys
from pathlib import Path

C = 10**6            # |x|, |y| <= C
MAX_TOTAL = 200_000  # sum of corners over all plots

Pt = tuple[int, int]


def cross(o: Pt, a: Pt, b: Pt) -> int:
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def twice_area(poly: list[Pt]) -> int:
    n = len(poly)
    return sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))


def on_seg(a: Pt, b: Pt, p: Pt) -> bool:
    return min(a[0], b[0]) <= p[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])


def seg_hit(a: Pt, b: Pt, c: Pt, d: Pt) -> bool:
    d1, d2, d3, d4 = cross(c, d, a), cross(c, d, b), cross(a, b, c), cross(a, b, d)
    if ((d1 > 0 > d2) or (d1 < 0 < d2)) and ((d3 > 0 > d4) or (d3 < 0 < d4)):
        return True
    return ((d1 == 0 and on_seg(c, d, a)) or (d2 == 0 and on_seg(c, d, b))
            or (d3 == 0 and on_seg(a, b, c)) or (d4 == 0 and on_seg(a, b, d)))


def is_simple(poly: list[Pt]) -> bool:
    n = len(poly)
    for i in range(n):
        for j in range(i + 1, n):
            if j == i + 1 or (i == 0 and j == n - 1):
                continue
            if seg_hit(poly[i], poly[(i + 1) % n], poly[j], poly[(j + 1) % n]):
                return False
    # neighbouring edges may only share their corner: no folding back on a line
    for i in range(n):
        a, b, c = poly[i - 1], poly[i], poly[(i + 1) % n]
        if cross(a, b, c) == 0 and (b[0] - a[0]) * (c[0] - b[0]) + (b[1] - a[1]) * (c[1] - b[1]) < 0:
            return False
    return True


def orient(rng: random.Random, poly: list[Pt]) -> list[Pt]:
    """Random starting corner and random direction."""
    k = rng.randrange(len(poly))
    poly = poly[k:] + poly[:k]
    if rng.random() < 0.5:
        poly.reverse()
    return poly


def triangle(rng: random.Random, c: int) -> list[Pt]:
    while True:
        t = [(rng.randint(-c, c), rng.randint(-c, c)) for _ in range(3)]
        if cross(*t) != 0:
            return t


def hull(points: list[Pt]) -> list[Pt]:
    pts = sorted(set(points))
    if len(pts) < 3:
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


def convex(rng: random.Random, want: int, r: int) -> list[Pt]:
    """Strictly convex (no three corners on a line): hull of points near a circle of radius r."""
    cx, cy = rng.randint(-C + r, C - r), rng.randint(-C + r, C - r)
    import math
    while True:
        pts = []
        for _ in range(want * 2):
            t = rng.random() * 2 * math.pi
            rr = r - rng.randint(0, max(1, r // 100000))
            pts.append((cx + round(rr * math.cos(t)), cy + round(rr * math.sin(t))))
        h = hull(pts)
        if len(h) >= 3:
            return h[:]


def angle_key_less(a: Pt, b: Pt) -> bool:
    """Exact angle order of directions a, b around the origin, starting at angle 0."""
    ha = 0 if (a[1] > 0 or (a[1] == 0 and a[0] > 0)) else 1
    hb = 0 if (b[1] > 0 or (b[1] == 0 and b[0] > 0)) else 1
    if ha != hb:
        return ha < hb
    return a[0] * b[1] - a[1] * b[0] > 0


def star(rng: random.Random, k: int, r: int) -> list[Pt]:
    """Corners on k distinct rays from a centre (exact angle sort), random distance on each ray.
    Every angular gap < pi, so the walk around the centre never crosses itself."""
    import functools
    import math
    cx, cy = rng.randint(-C + r, C - r), rng.randint(-C + r, C - r)
    lim = max(2, math.isqrt(r) // 2, math.isqrt(k) + 3)   # enough primitive directions for k rays
    assert r >= lim
    while True:
        dirs = set()
        while len(dirs) < k:
            dx, dy = rng.randint(-lim, lim), rng.randint(-lim, lim)
            if (dx, dy) != (0, 0) and math.gcd(dx, dy) == 1:
                dirs.add((dx, dy))
        ds = sorted(dirs, key=functools.cmp_to_key(lambda a, b: -1 if angle_key_less(a, b) else 1))
        if all(ds[i][0] * ds[(i + 1) % k][1] - ds[i][1] * ds[(i + 1) % k][0] > 0 for i in range(k)):
            break
    poly = []
    for dx, dy in ds:
        top = r // max(abs(dx), abs(dy))
        t = rng.randint(max(1, top // 6), top)
        poly.append((cx + t * dx, cy + t * dy))
    return poly


def zigzag(rng: random.Random, k: int, width: int, height: int, x0: int, y0: int) -> list[Pt]:
    """x-monotone: a left and a right corner on y = y0, the upper chain strictly above y0 and
    the lower chain strictly below it, both with strictly increasing x. Heights jump between
    near the axis and far from it, so most corners are reflex."""
    inner = k - 2
    up_n = inner // 2
    lo_n = inner - up_n
    xs_up = sorted(rng.sample(range(x0 + 1, x0 + width), up_n))
    xs_lo = sorted(rng.sample(range(x0 + 1, x0 + width), lo_n))
    upper = [(x, y0 + (rng.randint(1, 3) if i % 2 else rng.randint(height // 2, height))) for i, x in enumerate(xs_up)]
    lower = [(x, y0 - (rng.randint(1, 3) if i % 2 else rng.randint(height // 2, height))) for i, x in enumerate(xs_lo)]
    return [(x0, y0)] + lower + [(x0 + width, y0)] + upper[::-1]


def comb(rng: random.Random, teeth: int, w: int, base: int, x0: int, y0: int) -> list[Pt]:
    """Rectilinear comb: a bar of height `base` with `teeth` teeth of width w on top, gaps of w.
    The bottom edge gets extra corners in its middle (three consecutive corners on one line)."""
    span = (2 * teeth - 1) * w
    poly = [(x0, y0)]
    poly += [(x, y0) for x in sorted(rng.sample(range(x0 + 1, x0 + span), min(teeth, span - 1)))]
    poly.append((x0 + span, y0))
    for t in range(teeth - 1, -1, -1):
        left, h = x0 + 2 * t * w, base + rng.randint(1, 20 * w)
        poly += [(left + w, y0 + h), (left, y0 + h)]
        if t > 0:
            poly += [(left, y0 + base), (left - w, y0 + base)]
    return poly


def split_edges(rng: random.Random, poly: list[Pt], k: int) -> list[Pt]:
    """Insert a corner in the middle of up to k random edges whose midpoint is a lattice point
    (a 180-degree corner: three consecutive corners on one line)."""
    n = len(poly)
    picks = set(rng.sample(range(n), min(k, n)))
    out: list[Pt] = []
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        out.append(a)
        if i in picks and (a[0] + b[0]) % 2 == 0 and (a[1] + b[1]) % 2 == 0:
            out.append(((a[0] + b[0]) // 2, (a[1] + b[1]) // 2))
    return out


def turn_stats(p: list[Pt]) -> tuple[int, int]:
    """(reflex corners, 180-degree corners) of a simple polygon."""
    n = len(p)
    s = twice_area(p)
    turns = [cross(p[i - 1], p[i], p[(i + 1) % n]) for i in range(n)]
    return sum(1 for t in turns if t * s < 0), sum(1 for t in turns if t == 0)


def validate(plots: list[list[Pt]], kind: str) -> None:
    total = sum(len(p) for p in plots)
    assert 1 <= len(plots) and total <= MAX_TOTAL, total
    for p in plots:
        assert len(p) >= 3
        assert len(set(p)) == len(p), "repeated corner"
        for x, y in p:
            assert -C <= x <= C and -C <= y <= C
        assert twice_area(p) != 0
        if kind == "tri":
            assert len(p) == 3
        if kind in ("tri", "convex"):
            n = len(p)
            s = [cross(p[i - 1], p[i], p[(i + 1) % n]) for i in range(n)]
            assert all(v > 0 for v in s) or all(v < 0 for v in s), "not strictly convex"
        elif len(p) <= 400:
            assert is_simple(p), "not simple"
    if kind in ("tri", "convex"):
        assert all(turn_stats(p) == (0, 0) for p in plots)
    elif kind == "any":                       # a testcase of the last subtask (not a random check)
        assert any(turn_stats(p)[0] > 0 for p in plots), "no reflex corner"
        if len(plots) > 1:
            assert any(turn_stats(p)[0] > 0 and twice_area(p) > 0 for p in plots), "no CCW plot with a reflex corner"
            assert any(turn_stats(p)[0] > 0 and twice_area(p) < 0 for p in plots), "no CW plot with a reflex corner"


def main() -> None:
    out = Path(sys.argv[1])
    cases: list[tuple[str, list[list[Pt]]]] = []

    # --- subtask 1: triangles
    cases.append(("tri", [[(0, 0), (4, 0), (0, 3)], [(0, 0), (0, 3), (4, 0)], [(-1, -1), (1, 1), (5, -2)]]))
    rng = random.Random(20261205 + 1001)
    cases.append(("tri", [orient(rng, triangle(rng, rng.choice([10, 1000, C]))) for _ in range(800)]))
    rng = random.Random(20261205 + 1002)
    big = [orient(rng, triangle(rng, C)) for _ in range(6000)]
    big += [orient(rng, [(-C, -C), (C, -C), (C, C)]), orient(rng, [(-C, C), (C, C), (-C, -C)])]
    cases.append(("tri", big))

    # --- subtask 2: convex, no three consecutive corners on a line
    rng = random.Random(20261205 + 1004)
    cases.append(("convex", [orient(rng, convex(rng, rng.randint(3, 12), rng.choice([20, 500, 10**5]))) for _ in range(300)]))
    rng = random.Random(20261205 + 1005)
    plots = [orient(rng, convex(rng, rng.randint(50, 400), rng.choice([10**4, 10**5, 4 * 10**5]))) for _ in range(40)]
    plots.append(orient(rng, [(-C, -C), (C, -C), (C, C), (-C, C)]))
    cases.append(("convex", plots))
    rng = random.Random(20261205 + 1006)
    plots = [orient(rng, convex(rng, 6000, C - 10)) for _ in range(2)]
    plots += [orient(rng, convex(rng, rng.randint(3, 40), rng.choice([100, 10**4, 10**5]))) for _ in range(400)]
    cases.append(("convex", plots))

    # --- subtask 3: any simple polygon
    rng = random.Random(20261205 + 1007)
    cases.append(("any", [orient(rng, zigzag(rng, MAX_TOTAL, 2 * C - 2, C - 1, -C + 1, 0))]))   # 200,000 corners
    rng = random.Random(20261205 + 1008)
    plots = [orient(rng, star(rng, rng.randint(3, 60), rng.choice([50, 5000, 10**5]))) for _ in range(150)]
    plots += [orient(rng, zigzag(rng, rng.randint(4, 60), rng.randint(200, 10**5), rng.randint(10, 10**5),
                                 rng.randint(-C, 0), rng.randint(-C // 2, C // 2))) for _ in range(150)]
    plots = [orient(rng, split_edges(rng, p, len(p) // 3)) if i % 2 else p for i, p in enumerate(plots)]
    cases.append(("any", plots))
    rng = random.Random(20261205 + 1009)
    plots = [orient(rng, comb(rng, rng.randint(1, 30), rng.randint(1, 50), rng.randint(1, 50),
                              rng.randint(-C, 0), rng.randint(-C, 0))) for _ in range(120)]
    plots += [orient(rng, star(rng, 3000, C - 1000)), orient(rng, comb(rng, 2000, 200, 300, -C, -C))]
    cases.append(("any", plots))
    rng = random.Random(20261205 + 1010)
    plots = [orient(rng, split_edges(rng, zigzag(rng, 20000, 2 * C, C, -C, 0), 8000))]
    plots += [orient(rng, star(rng, rng.randint(3, 300), rng.choice([1000, 10**5, C - 1]))) for _ in range(30)]
    plots += [orient(rng, comb(rng, rng.randint(1, 200), rng.randint(1, 100), rng.randint(1, 100),
                               rng.randint(-C, 0), rng.randint(-C, 0))) for _ in range(30)]
    rng.shuffle(plots)
    cases.append(("any", plots))

    assert len(cases) == 10
    for index, (kind, plots) in enumerate(cases, start=1):
        validate(plots, kind)
        if index >= 8:
            assert any(turn_stats(p)[1] > 0 for p in plots), "no 180-degree corner"
        lines = [str(len(plots))]
        for p in plots:
            lines.append(str(len(p)))
            lines += [f"{x} {y}" for x, y in p]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
