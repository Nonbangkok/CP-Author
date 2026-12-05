# Python reference for lp_geo03_fence_posts (must pass under the judge's x4 time).
# Independent route from solution.cpp for the sheep: the rope is split into its
# lower and upper chains, both ordered by x; a sheep strictly between the
# leftmost and rightmost x is located with bisect on the chains' x lists and one
# cross product against each chain (above the lower one and below the upper one
# = inside). Sheep at the extreme x are checked against the vertical side there.
# Twice the area is the plain shoelace sum (Python ints never overflow).
import sys
from bisect import bisect_right


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, m = int(data[0]), int(data[1])
    vals = list(map(int, data[2:2 + 2 * (n + m)]))
    pts = sorted(set(zip(vals[0:2 * n:2], vals[1:2 * n:2])))
    qx = vals[2 * n::2]
    qy = vals[2 * n + 1::2]

    def chain(seq):
        h = []
        for p in seq:
            while len(h) >= 2:
                (ox, oy), (ax, ay) = h[-2], h[-1]
                if (ax - ox) * (p[1] - oy) - (ay - oy) * (p[0] - ox) <= 0:
                    h.pop()
                else:
                    break
            h.append(p)
        return h

    lower = chain(pts)
    upper = chain(reversed(pts))
    if len(pts) == 1:
        corners = 1
        ring = pts
    else:
        ring = lower[:-1] + upper[:-1]
        corners = len(ring)
    area2 = 0
    for i in range(len(ring)):
        x1, y1 = ring[i]
        x2, y2 = ring[(i + 1) % len(ring)]
        area2 += x1 * y2 - x2 * y1

    xmin, xmax = pts[0][0], pts[-1][0]
    left_lo, left_hi = pts[0][1], max(y for x, y in pts if x == xmin)
    right_lo, right_hi = min(y for x, y in pts if x == xmax), pts[-1][1]
    top = upper[::-1]                                   # left to right along the top
    lx = [p[0] for p in lower]
    tx = [p[0] for p in top]
    inside = on = 0
    for x, y in zip(qx, qy):
        if x < xmin or x > xmax:
            continue
        if x == xmin:
            if left_lo <= y <= left_hi:
                on += 1
            continue
        if x == xmax:
            if right_lo <= y <= right_hi:
                on += 1
            continue
        i = bisect_right(lx, x) - 1
        ax, ay = lower[i]
        bx, by = lower[i + 1]
        cl = (bx - ax) * (y - ay) - (by - ay) * (x - ax)          # > 0: above the lower chain
        if cl < 0:
            continue
        j = bisect_right(tx, x) - 1
        ax, ay = top[j]
        bx, by = top[j + 1]
        cu = (bx - ax) * (y - ay) - (by - ay) * (x - ax)          # < 0: below the upper chain
        if cu > 0:
            continue
        if cl > 0 and cu < 0:
            inside += 1
        else:
            on += 1
    print(corners, area2)
    print(inside, on, m - inside - on)


main()
