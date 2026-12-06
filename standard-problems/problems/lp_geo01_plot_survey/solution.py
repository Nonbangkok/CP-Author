# Python reference for lp_geo01_plot_survey (must pass under the judge's x4 time).
# Independent route from solution.cpp:
# * area: a fan of triangles from the first corner, sum of
#   cross(p[i] - p[0], p[i+1] - p[0]) for i = 1 .. n-2 (no origin);
# * direction: the turn at the lowest (then leftmost) corner, which is always a
#   strictly convex corner of a simple polygon, so its turn has the walk's sign;
# * reflex corners: turns with the opposite sign, turns of 0 not counted.
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    plots = int(data[0])
    pos = 1
    out = []
    for _ in range(plots):
        n = int(data[pos])
        pos += 1
        xs = list(map(int, data[pos:pos + 2 * n:2]))
        ys = list(map(int, data[pos + 1:pos + 2 * n:2]))
        pos += 2 * n
        x0, y0 = xs[0], ys[0]
        s = 0
        px, py = xs[1] - x0, ys[1] - y0
        for i in range(2, n):
            qx, qy = xs[i] - x0, ys[i] - y0
            s += px * qy - py * qx
            px, py = qx, qy
        turns = [(xs[i] - xs[i - 1]) * (ys[(i + 1) % n] - ys[i]) - (ys[i] - ys[i - 1]) * (xs[(i + 1) % n] - xs[i])
                 for i in range(n)]
        low = min(range(n), key=lambda i: (ys[i], xs[i]))
        ccw = turns[low] > 0
        reflex = sum(1 for t in turns if (t < 0 if ccw else t > 0))
        out.append(f"{abs(s)} {'CCW' if ccw else 'CW'} {reflex}")
    sys.stdout.write("\n".join(out) + "\n")


main()
