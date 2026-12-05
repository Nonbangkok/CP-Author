# Python reference for lp_geo01_plot_survey (must pass under the judge's x4 time).
# Independent route from solution.cpp: a fan of triangles from the first corner,
# sum of cross(p[i] - p[0], p[i+1] - p[0]) for i = 1 .. n-2, which is the same
# twice-signed-area without the origin.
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
        out.append(f"{abs(s)} {'CCW' if s > 0 else 'CW'}")
    sys.stdout.write("\n".join(out) + "\n")


main()
