# Python reference for lp_scc02_treasure_walk (must pass under the judge's x4 time).
# Independent route from solution.cpp: Kosaraju (finish order on the trails,
# then walks on the reversed trails), both passes iterative. Kosaraju hands out
# district ids in topological order, so the DP runs from the last id down.
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, m, k = int(data[0]), int(data[1]), int(data[2])
    r = [0] + [int(x) for x in data[3:3 + n]]
    pos = 3 + n
    is_exit = [False] * (n + 1)
    for x in data[pos:pos + k]:
        is_exit[int(x)] = True
    pos += k
    ea = list(map(int, data[pos:pos + 2 * m:2]))
    eb = list(map(int, data[pos + 1:pos + 2 * m:2]))
    g = [[] for _ in range(n + 1)]
    rg = [[] for _ in range(n + 1)]
    for a, b in zip(ea, eb):
        g[a].append(b)
        rg[b].append(a)

    seen = [False] * (n + 1)
    it = [0] * (n + 1)
    order = []
    for s in range(1, n + 1):
        if seen[s]:
            continue
        seen[s] = True
        st = [s]
        while st:
            u = st[-1]
            adj = g[u]
            i = it[u]
            if i < len(adj):
                it[u] = i + 1
                v = adj[i]
                if not seen[v]:
                    seen[v] = True
                    st.append(v)
            else:
                order.append(u)
                st.pop()

    comp = [-1] * (n + 1)
    members = []
    c = 0
    for s in reversed(order):
        if comp[s] != -1:
            continue
        comp[s] = c
        group = [s]
        st = [s]
        while st:
            u = st.pop()
            for v in rg[u]:
                if comp[v] == -1:
                    comp[v] = c
                    group.append(v)
                    st.append(v)
        members.append(group)
        c += 1

    best = [-1] * c
    for cid in range(c - 1, -1, -1):
        val = 0
        tail = -1
        for u in members[cid]:
            val += r[u]
            if is_exit[u] and tail < 0:
                tail = 0
            for v in g[u]:
                b = best[comp[v]]
                if b > tail and comp[v] != cid:
                    tail = b
        if tail >= 0:
            best[cid] = val + tail
    sys.stdout.write("\n".join([str(best[comp[v]]) for v in range(1, n + 1)]) + "\n")


main()
