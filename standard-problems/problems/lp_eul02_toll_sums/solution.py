# Python reference for lp_eul02_toll_sums (must pass under the judge's x4 time).
# Independent route: the entry/exit Euler tour. Every town v gets an entry slot
# and an exit slot in a sequence of length 2N; a value put +c at entry(a) and
# -c at exit(a) shows up in the prefix up to entry(v) exactly when a is an
# ancestor of v (or v itself). Three such Fenwick trees:
#   f0: the set part of each toll (pv), so P0(v) = sum of pv over ancestors;
#   f1: the raises x of each district, so P1(v) = all raises that hit v;
#   f2: x * depth(u) of each raise of district u.
# The toll of v is pv(v) + P1(v), and the sum from town 1 to v is
# S(v) = P0(v) + (depth(v) + 1) * P1(v) - P2(v). The LCA comes from the same
# tour: among the towns entered between entry(u) and entry(v), the shallowest
# one's parent (or u itself when u is an ancestor of v), with a sparse table
# over (depth, town) pairs. path = S(u) + S(v) - 2 S(l) + toll(l). No recursion.
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, q = int(data[0]), int(data[1])
    w = [0] + [int(x) for x in data[2:2 + n]]
    adj = [[] for _ in range(n + 1)]
    for i in range(2, n + 1):
        p = int(data[n + i])
        adj[i].append(p)
        adj[p].append(i)
    par = [0] * (n + 1)
    depth = [0] * (n + 1)
    ent = [0] * (n + 1)
    ext = [0] * (n + 1)
    pre = []                                   # towns in entry order
    st = [1]
    par[1] = 0
    it = [0] * (n + 1)
    ent[1] = 1
    t = 1
    pre.append(1)
    while st:                                  # iterative DFS with explicit exits
        u = st[-1]
        a = adj[u]
        i = it[u]
        while i < len(a) and a[i] == par[u]:
            i += 1
        if i < len(a):
            v = a[i]
            it[u] = i + 1
            par[v] = u
            depth[v] = depth[u] + 1
            t += 1
            ent[v] = t
            pre.append(v)
            st.append(v)
        else:
            it[u] = i
            t += 1
            ext[u] = t
            st.pop()
    m = 2 * n
    f0 = [0] * (m + 1)
    f1 = [0] * (m + 1)
    f2 = [0] * (m + 1)
    pv = w
    for v in range(1, n + 1):
        f0[ent[v]] += w[v]
        f0[ext[v]] -= w[v]
    for i in range(1, m + 1):
        j = i + (i & -i)
        if j <= m:
            f0[j] += f0[i]
    # sparse table over pre (0-based by entry rank) of keys depth * BIG + town
    big = n + 1
    rank = [0] * (n + 1)
    for r, v in enumerate(pre):
        rank[v] = r
    row = [depth[v] * big + v for v in pre]
    table = [row]
    k = 1
    while 2 * k <= n:
        prev = table[-1]
        row = [a if a < b else b for a, b in zip(prev, prev[k:])]
        table.append(row)
        k *= 2

    def lca(u: int, v: int) -> int:
        if u == v:
            return u
        a, b = rank[u], rank[v]
        if a > b:
            a, b = b, a
        a += 1                                 # towns entered after the earlier one
        j = (b - a + 1).bit_length() - 1
        row = table[j]
        x, y = row[a], row[b - (1 << j) + 1]
        best = (x if x < y else y) % big
        return par[best]

    def sums(v: int):
        i = ent[v]
        a = b = c = 0
        while i:
            a += f0[i]
            b += f1[i]
            c += f2[i]
            i &= i - 1
        return a + (depth[v] + 1) * b - c, b

    def put(f, u: int, d: int) -> None:
        i = ent[u]
        while i <= m:
            f[i] += d
            i += i & -i
        i = ext[u]
        while i <= m:
            f[i] -= d
            i += i & -i

    out = []
    pos = 1 + 2 * n
    for _ in range(q):
        typ, u, v = data[pos], int(data[pos + 1]), int(data[pos + 2])
        pos += 3
        if typ == b"1":
            _, raised = sums(u)
            d = v - pv[u] - raised
            pv[u] += d
            put(f0, u, d)
        elif typ == b"3":
            put(f1, u, v)
            put(f2, u, v * depth[u])
        else:
            l = lca(u, v)
            su, _ = sums(u)
            sv, _ = sums(v)
            sl, raised = sums(l)
            out.append(su + sv - 2 * sl + pv[l] + raised)
    sys.stdout.write("\n".join(map(str, out)) + "\n")


main()
