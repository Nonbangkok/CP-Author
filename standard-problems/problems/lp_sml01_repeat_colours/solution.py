# Python reference for lp_sml01_repeat_colours (must pass under the judge's x4 time).
# Independent route from solution.cpp: BFS order, subtree sizes from walking it
# backwards, and every boss inherits the dict of its largest team (its heavy
# child) instead of swapping; its own colour and every other team's dict are
# then added in. rep counts the colours seen at least twice.
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    col = [0] + [int(x) for x in data[1:1 + n]]
    par = [0, 0] + [int(x) for x in data[1 + n:2 * n]]
    child = [[] for _ in range(n + 1)]
    for i in range(2, n + 1):
        child[par[i]].append(i)
    order = [1]
    for u in order:
        order.extend(child[u])
    sz = [1] * (n + 1)
    heavy = [0] * (n + 1)
    for v in reversed(order):
        if v != 1:
            p = par[v]
            sz[p] += sz[v]
            if heavy[p] == 0 or sz[v] > sz[heavy[p]]:
                heavy[p] = v
    maps = [None] * (n + 1)
    rep = [0] * (n + 1)
    for u in reversed(order):
        h = heavy[u]
        if h:
            d = maps[h]
            r = rep[h]
            maps[h] = None
        else:
            d = {}
            r = 0
        k = col[u]
        x = d.get(k, 0)
        if x == 1:
            r += 1
        d[k] = x + 1
        for v in child[u]:
            if v == h:
                continue
            get = d.get
            for k, cnt in maps[v].items():
                x = get(k, 0)
                if x < 2 and x + cnt >= 2:
                    r += 1
                d[k] = x + cnt
            maps[v] = None
        maps[u] = d
        rep[u] = r
    sys.stdout.write("\n".join(map(str, rep[1:])) + "\n")


main()
