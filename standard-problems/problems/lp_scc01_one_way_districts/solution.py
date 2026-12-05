# Python reference for lp_scc01_one_way_districts (must pass under the judge's x4 time).
# Independent route from solution.cpp: Tarjan's one-pass low-link, iterative
# with an explicit call stack. A node is still on Tarjan's stack exactly when
# it was visited and has no district yet.
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, m = int(data[0]), int(data[1])
    ea = data[2:2 + 2 * m:2]
    eb = data[3:3 + 2 * m:2]
    ea = list(map(int, ea))
    eb = list(map(int, eb))
    g = [[] for _ in range(n + 1)]
    for a, b in zip(ea, eb):
        g[a].append(b)

    index = [0] * (n + 1)
    low = [0] * (n + 1)
    comp = [-1] * (n + 1)
    it = [0] * (n + 1)
    tstack = []
    counter = 0
    c = 0
    sizes = []
    for s in range(1, n + 1):
        if index[s]:
            continue
        counter += 1
        index[s] = low[s] = counter
        tstack.append(s)
        call = [s]
        while call:
            u = call[-1]
            adj = g[u]
            i = it[u]
            if i < len(adj):
                it[u] = i + 1
                v = adj[i]
                if not index[v]:
                    counter += 1
                    index[v] = low[v] = counter
                    tstack.append(v)
                    call.append(v)
                elif comp[v] == -1 and index[v] < low[u]:
                    low[u] = index[v]
            else:
                call.pop()
                lu = low[u]
                if call:
                    p = call[-1]
                    if lu < low[p]:
                        low[p] = lu
                if lu == index[u]:
                    size = 0
                    while True:
                        w = tstack.pop()
                        comp[w] = c
                        size += 1
                        if w == u:
                            break
                    sizes.append(size)
                    c += 1

    leaves = [False] * c
    for a, b in zip(ea, eb):
        ca = comp[a]
        if ca != comp[b]:
            leaves[ca] = True
    dead = c - sum(leaves)
    print(c, max(sizes), dead)


main()
