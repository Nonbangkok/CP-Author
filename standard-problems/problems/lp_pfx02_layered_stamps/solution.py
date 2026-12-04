# Python reference for lp_pfx02_layered_stamps (must pass under the judge's x4 time).
import sys
from itertools import accumulate
from operator import add


def prefix_2d(rows: list[list[int]]) -> list[list[int]]:
    """2D prefix sum: running sum along each row, plus the finished row above."""
    out = [rows[0]]
    above = rows[0]
    for row in rows[1:]:
        above = list(map(add, above, accumulate(row)))
        out.append(above)
    return out


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, m, k, q = int(data[0]), int(data[1]), int(data[2]), int(data[3])
    d = [[0] * (m + 2) for _ in range(n + 2)]
    pos = 4
    for _ in range(k):
        r1, c1, r2, c2, w = (int(x) for x in data[pos:pos + 5])
        pos += 5
        top, bottom = d[r1], d[r2 + 1]
        top[c1] += w
        top[c2 + 1] -= w
        bottom[c1] -= w
        bottom[c2 + 1] += w
    totals = prefix_2d(prefix_2d(d))  # row/column 0 stay 0, so the lookups below work
    out = []
    for _ in range(q):
        r1, c1, r2, c2 = (int(x) for x in data[pos:pos + 4])
        pos += 4
        top, bottom = totals[r1 - 1], totals[r2]
        out.append(bottom[c2] - top[c2] - bottom[c1 - 1] + top[c1 - 1])
    sys.stdout.write("\n".join(map(str, out)) + "\n")


main()
