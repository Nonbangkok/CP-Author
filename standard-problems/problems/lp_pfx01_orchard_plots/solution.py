# Python reference for lp_pfx01_orchard_plots (must pass under the judge's x4 time).
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, m, q = int(data[0]), int(data[1]), int(data[2])
    pos = 3
    p = [[0] * (m + 1)]
    for _ in range(n):
        above = p[-1]
        row = [0] * (m + 1)
        run = 0  # sum of this row's cells so far
        for j in range(1, m + 1):
            run += int(data[pos])
            pos += 1
            row[j] = above[j] + run
        p.append(row)
    out = []
    for _ in range(q):
        r1, c1, r2, c2 = int(data[pos]), int(data[pos + 1]), int(data[pos + 2]), int(data[pos + 3])
        pos += 4
        top, bottom = p[r1 - 1], p[r2]
        out.append(bottom[c2] - top[c2] - bottom[c1 - 1] + top[c1 - 1])
    sys.stdout.write("\n".join(map(str, out)) + "\n")


main()
