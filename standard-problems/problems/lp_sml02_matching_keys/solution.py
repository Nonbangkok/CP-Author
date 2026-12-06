# Python reference for lp_sml02_matching_keys (must pass under the judge's x4 time).
# Independent route from solution.cpp: BFS order, subtree sizes from walking it
# backwards, and every master inherits the dict of its largest school (its
# heavy child). Its own key is matched and added first; then for every other
# school the whole dict is matched against K - k before any of it is added.
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, K = int(data[0]), int(data[1])
    key = [0] + [int(x) for x in data[2:2 + n]]
    par = [0, 0] + [int(x) for x in data[2 + n:1 + 2 * n]]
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
    ans = [0] * (n + 1)
    for u in reversed(order):
        h = heavy[u]
        total = 0
        if h:
            d = maps[h]
            maps[h] = None
        else:
            d = {}
        get = d.get
        k = key[u]
        total += get(K - k, 0)
        d[k] = get(k, 0) + 1
        for v in child[u]:
            total += ans[v]
            if v == h:
                continue
            m = maps[v]
            for k, c in m.items():
                t = get(K - k)
                if t:
                    total += c * t
            for k, c in m.items():
                d[k] = get(k, 0) + c
            maps[v] = None
        maps[u] = d
        ans[u] = total
    sys.stdout.write("\n".join(map(str, ans[1:])) + "\n")


main()
