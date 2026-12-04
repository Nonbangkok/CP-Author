# Python reference for lp_tdp03_through_the_town (must pass under the judge's x4
# time). Same two passes as solution.cpp: top-2 downward branches with the child
# that gives the best one, then the upward value; answer d1 + max(d2, up).
# Iterative DFS order, no recursion.
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    adj = [[] for _ in range(n + 1)]
    pos = 1
    for _ in range(n - 1):
        u, v, w = int(data[pos]), int(data[pos + 1]), int(data[pos + 2])
        pos += 3
        adj[u].append((v, w))
        adj[v].append((u, w))

    parent = [0] * (n + 1)
    pw = [0] * (n + 1)
    order = []
    st = [1]
    while st:
        u = st.pop()
        order.append(u)
        pu = parent[u]
        for v, w in adj[u]:
            if v != pu:
                parent[v] = u
                pw[v] = w
                st.append(v)

    d1 = [0] * (n + 1)
    d2 = [0] * (n + 1)
    from1 = [0] * (n + 1)
    for i in range(n - 1, 0, -1):
        v = order[i]
        p = parent[v]
        length = d1[v] + pw[v]
        if length > d1[p]:
            d2[p] = d1[p]
            d1[p] = length
            from1[p] = v
        elif length > d2[p]:
            d2[p] = length
    up = [0] * (n + 1)
    for i in range(1, n):
        v = order[i]
        p = parent[v]
        other = d2[p] if from1[p] == v else d1[p]
        up[v] = pw[v] + (up[p] if up[p] > other else other)
    sys.stdout.write("\n".join(str(d1[v] + max(d2[v], up[v])) for v in range(1, n + 1)) + "\n")


main()
