# Python reference for lp_spt02_fading_signal (must pass under the judge's x4
# time). Same idea as solution.cpp: a gcd sparse table built one level at a
# time with map(gcd, ...), then binary lifting from the largest block down,
# taking a block while the gcd stays > k. 0-based positions inside.
import sys
from math import gcd


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, q = int(data[0]), int(data[1])
    table = [list(map(int, data[2:2 + n]))]
    j = 1
    while 2 * j <= n:
        prev = table[-1]
        table.append(list(map(gcd, prev[:n - 2 * j + 1], prev[j:n - j + 1])))
        j *= 2
    levels = [(1 << k, table[k]) for k in range(len(table) - 1, -1, -1)]
    out = []
    it = iter(data[2 + n:2 + n + 2 * q])
    for ls, ks in zip(it, it):
        pos = int(ls) - 1
        lim = int(ks)
        g = 0
        for step, t in levels:
            if pos + step <= n:
                h = gcd(g, t[pos])
                if h > lim:
                    g = h
                    pos += step
        out.append(str(pos + 1) if pos < n else "-1")
    sys.stdout.write("\n".join(out) + "\n")


main()
