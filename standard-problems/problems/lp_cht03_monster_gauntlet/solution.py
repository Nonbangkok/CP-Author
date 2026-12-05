# Python reference for lp_cht03_monster_gauntlet: the same dp and Li Chao
# tree as solution.cpp (line j: slope f_j, intercept g[j] - f_j S[j], asked
# at x = S[i]; the tree runs over the sorted distinct S[1..N]). Node lines
# live in two flat lists; an empty node has TM = None. Loops only.
import sys
from bisect import bisect_left


def main():
    data = sys.stdin.buffer.read().split()
    n, F = int(data[0]), int(data[1])
    s = data[2:2 + n]
    f = [0] + [int(x) for x in data[2 + n:2 + 2 * n]]
    u = [0] + [int(x) for x in data[2 + 2 * n:2 + 3 * n]]
    S = [0] * (n + 1)
    acc = 0
    for i in range(n):
        acc += int(s[i])
        S[i + 1] = acc
    xs = sorted(set(S[1:]))
    K = len(xs)
    TM = [None] * (4 * K)
    TB = [0] * (4 * K)

    def add(m, b):
        v, l, r = 1, 0, K - 1
        while True:
            cm = TM[v]
            if cm is None:
                TM[v] = m
                TB[v] = b
                return
            cb = TB[v]
            mid = (l + r) >> 1
            xl = xs[l]
            xm = xs[mid]
            win_l = m * xl + b < cm * xl + cb
            win_m = m * xm + b < cm * xm + cb
            if win_m:
                TM[v] = m
                TB[v] = b
                m, b = cm, cb
            if l == r:
                return
            if win_l != win_m:
                v = 2 * v
                r = mid
            else:
                v = 2 * v + 1
                l = mid + 1

    add(F, 0)
    best = 0
    for i in range(1, n + 1):
        x = S[i]
        idx = bisect_left(xs, x)
        v, l, r = 1, 0, K - 1
        best = None
        while True:
            cm = TM[v]
            if cm is not None:
                val = cm * x + TB[v]
                if best is None or val < best:
                    best = val
            if l == r:
                break
            mid = (l + r) >> 1
            if idx <= mid:
                v = 2 * v
                r = mid
            else:
                v = 2 * v + 1
                l = mid + 1
        if i < n:
            add(f[i], best + u[i] - f[i] * x)
    print(best)


main()
