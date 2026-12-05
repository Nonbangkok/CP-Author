# Python reference for lp_geo02_tangled_fence (must pass under the judge's x4 time).
# Independent route from solution.cpp: for every piece j, last[j] = the largest
# i <= j - 2 whose piece meets s_j (or -1). The stretch ending at piece r may
# start no earlier than max(last[j] for j <= r) + 1, and a longest stretch
# always starts exactly there, so one prefix maximum gives every candidate.
# The orientation of each post against the line of s_j is computed once per j
# and two posts on the same strict side reject a piece without a full test.
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    X = list(map(int, data[1:1 + 2 * n:2]))
    Y = list(map(int, data[2:2 + 2 * n:2]))
    m = n - 1
    best, start = 0, 0
    lo = 0                                         # max(last[j]) + 1 so far
    for j in range(m):
        cx, cy, dx, dy = X[j], Y[j], X[j + 1], Y[j + 1]
        ux, uy = dx - cx, dy - cy
        found = -1
        if j >= 2:
            # walk i = j - 2 down to lo; anything below lo cannot change the answer
            nxt = ux * (Y[j - 1] - cy) - uy * (X[j - 1] - cx)   # side of post i + 1 = j - 1
            for i in range(j - 2, lo - 1, -1):
                ax, ay = X[i], Y[i]
                cur = ux * (ay - cy) - uy * (ax - cx)            # side of post i
                if (cur > 0 and nxt > 0) or (cur < 0 and nxt < 0):
                    nxt = cur
                    continue
                bx, by = X[i + 1], Y[i + 1]
                vx, vy = bx - ax, by - ay
                s3 = vx * (cy - ay) - vy * (cx - ax)
                s4 = vx * (dy - ay) - vy * (dx - ax)
                hit = False
                if cur != 0 and nxt != 0:
                    hit = (s3 > 0 > s4) or (s3 < 0 < s4) or \
                        (s3 == 0 and min(ax, bx) <= cx <= max(ax, bx) and min(ay, by) <= cy <= max(ay, by)) or \
                        (s4 == 0 and min(ax, bx) <= dx <= max(ax, bx) and min(ay, by) <= dy <= max(ay, by))
                else:
                    hit = (cur == 0 and min(cx, dx) <= ax <= max(cx, dx) and min(cy, dy) <= ay <= max(cy, dy)) or \
                        (nxt == 0 and min(cx, dx) <= bx <= max(cx, dx) and min(cy, dy) <= by <= max(cy, dy)) or \
                        (s3 == 0 and min(ax, bx) <= cx <= max(ax, bx) and min(ay, by) <= cy <= max(ay, by)) or \
                        (s4 == 0 and min(ax, bx) <= dx <= max(ax, bx) and min(ay, by) <= dy <= max(ay, by))
                if hit:
                    found = i
                    break
                nxt = cur
        if found + 1 > lo:
            lo = found + 1
        if j - lo + 1 > best:
            best, start = j - lo + 1, lo
    print(best, start + 1)


main()
