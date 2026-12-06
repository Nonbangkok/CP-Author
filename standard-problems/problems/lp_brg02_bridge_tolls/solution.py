# Python reference for lp_brg02_bridge_tolls (must pass under the judge's x4 time).
# Independent route from solution.cpp: no bridge tree is ever built.
#   * One iterative DFS records the tree (preorder, parent, parent bridge).
#   * Graph bridges by counting non-tree bridges: each joins an island to one
#     of its ancestors; +1 at the lower end, -1 at the upper end, summed over
#     a subtree. The tree bridge above v is a graph bridge when the sum is 0.
#   * bd[v] = number of graph bridges on the DFS-tree path from the root to v.
#     Shrinking each 2-edge-connected group (a connected piece of the DFS tree)
#     turns the DFS tree into the bridge tree, and the group of lca(x, y) in
#     the DFS tree is the lca of the two groups there. So the bridge-tree
#     distance is bd[x] + bd[y] - 2 * bd[lca(x, y)], and the answer is
#     bd[u] + bd[v] + bd[w] - bd[lca(u,v)] - bd[lca(v,w)] - bd[lca(u,w)].
#   * LCA on the DFS tree by heavy-light decomposition.
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, m, q = int(data[0]), int(data[1]), int(data[2])
    ea = list(map(int, data[3:3 + 2 * m:2]))
    eb = list(map(int, data[4:4 + 2 * m:2]))
    adj = [[] for _ in range(n + 1)]
    for i in range(m):
        adj[ea[i]].append(i)
        adj[eb[i]].append(i)

    tin = [0] * (n + 1)
    par = [0] * (n + 1)
    pe = [-1] * (n + 1)
    dep = [0] * (n + 1)
    it = [0] * (n + 1)
    tree = [False] * m
    order = [1]
    tin[1] = 1
    timer = 1
    st = [1]
    while st:
        u = st[-1]
        lst = adj[u]
        i = it[u]
        while i < len(lst):
            e = lst[i]
            i += 1
            v = ea[e] ^ eb[e] ^ u
            if not tin[v]:
                break
        else:
            it[u] = i
            st.pop()
            continue
        it[u] = i
        timer += 1
        tin[v] = timer
        par[v] = u
        pe[v] = e
        dep[v] = dep[u] + 1
        tree[e] = True
        order.append(v)
        st.append(v)

    cover = [0] * (n + 1)
    for e in range(m):
        if tree[e]:
            continue
        a, b = ea[e], eb[e]
        if tin[a] < tin[b]:
            a, b = b, a
        cover[a] += 1
        cover[b] -= 1
    size = [1] * (n + 1)
    heavy = [0] * (n + 1)
    best = [0] * (n + 1)
    for v in reversed(order):
        p = par[v]
        if p:
            cover[p] += cover[v]
            size[p] += size[v]
            if size[v] > best[p]:
                best[p] = size[v]
                heavy[p] = v

    bd = [0] * (n + 1)
    head = [0] * (n + 1)
    head[1] = 1
    for v in order:
        p = par[v]
        if p:
            bd[v] = bd[p] + (1 if cover[v] == 0 else 0)
            head[v] = head[p] if heavy[p] == v else v

    def lca(a: int, b: int) -> int:
        while head[a] != head[b]:
            if dep[head[a]] < dep[head[b]]:
                a, b = b, a
            a = par[head[a]]
        return a if dep[a] < dep[b] else b

    out = []
    pos = 3 + 2 * m
    for _ in range(q):
        u = int(data[pos])
        v = int(data[pos + 1])
        w = int(data[pos + 2])
        pos += 3
        out.append(bd[u] + bd[v] + bd[w] - bd[lca(u, v)] - bd[lca(v, w)] - bd[lca(u, w)])
    sys.stdout.write('\n'.join(map(str, out)) + '\n')


main()
