# Python reference for lp_hld02_irrigation (must pass under the judge's x4
# time). The same heavy-light decomposition and the same chain ranges as
# solution.cpp (u-end ranges walked downwards in pos, v-end ranges upwards),
# but instead of a lazy segment tree it keeps "add A + B * p on [l, r]" in
# three Fenwick trees: twice the prefix sum up to x is a quadratic in x whose
# three coefficients are prefix sums of the trees. Python integers do not
# overflow, and the halving at the end is exact.
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, q = int(data[0]), int(data[1])
    idx = 2
    adj = [[] for _ in range(n + 1)]
    for i in range(2, n + 1):
        p = int(data[idx]); idx += 1
        adj[i].append(p)
        adj[p].append(i)
    par = [0] * (n + 1)
    dep = [0] * (n + 1)
    order = []
    st = [1]
    while st:
        u = st.pop()
        order.append(u)
        pu = par[u]
        du = dep[u] + 1
        for v in adj[u]:
            if v != pu:
                par[v] = u
                dep[v] = du
                st.append(v)
    sz = [1] * (n + 1)
    for i in range(n - 1, 0, -1):
        v = order[i]
        sz[par[v]] += sz[v]
    heavy = [0] * (n + 1)
    for i in range(1, n):
        v = order[i]
        p = par[v]
        if heavy[p] == 0 or sz[v] > sz[heavy[p]]:
            heavy[p] = v
    pos = [0] * (n + 1)
    head = [0] * (n + 1)
    head[1] = 1
    cur = 1                                   # positions 1..n for the Fenwick trees
    st = [1]
    while st:
        u = st.pop()
        pos[u] = cur
        cur += 1
        pu = par[u]
        hv = heavy[u]
        for v in adj[u]:
            if v != pu and v != hv:
                head[v] = v
                st.append(v)
        if hv:
            head[hv] = head[u]
            st.append(hv)

    # Twice the prefix sum up to x is c2 * x^2 + c1 * x + c0, where c2, c1, c0
    # are prefix sums of three Fenwick trees. Adding A + B * p on [l, r]:
    # from l on, 2 * sum_{p=l}^{x} = B x^2 + (2A + B) x + 2A(1 - l) - B l (l - 1);
    # from r + 1 on that quadratic is replaced by its constant value at x = r.
    f2 = [0] * (n + 1)
    f1 = [0] * (n + 1)
    f0 = [0] * (n + 1)

    def add_range(l, r, A, B):
        a2, a1, a0 = B, 2 * A + B, 2 * A * (1 - l) - B * l * (l - 1)
        i = l
        while i <= n:
            f2[i] += a2; f1[i] += a1; f0[i] += a0
            i += i & -i
        i = r + 1
        if i <= n:
            tot = a2 * r * r + a1 * r + a0
            b0 = tot - a0
            while i <= n:
                f2[i] -= a2; f1[i] -= a1; f0[i] += b0
                i += i & -i

    def prefix2(x):                           # twice the prefix sum up to x
        s2 = s1 = s0 = 0
        i = x
        while i:
            s2 += f2[i]; s1 += f1[i]; s0 += f0[i]
            i &= i - 1
        return (s2 * x + s1) * x + s0

    out = []
    fromU = []
    fromV = []
    for _ in range(q):
        t = data[idx]
        if t == b"2":
            u = int(data[idx + 1]); x = int(data[idx + 2]); idx += 3
            add_range(pos[u], pos[u] + sz[u] - 1, x, 0)
        elif t == b"3":
            u = int(data[idx + 1]); v = int(data[idx + 2]); idx += 3
            s = 0
            while head[u] != head[v]:
                if dep[head[u]] < dep[head[v]]:
                    u, v = v, u
                hu = head[u]
                s += prefix2(pos[u]) - prefix2(pos[hu] - 1)
                u = par[hu]
            if dep[u] > dep[v]:
                u, v = v, u
            s += prefix2(pos[v]) - prefix2(pos[u] - 1)
            out.append(s // 2)
        else:
            u = int(data[idx + 1]); v = int(data[idx + 2])
            x = int(data[idx + 3]); d = int(data[idx + 4]); idx += 5
            fromU.clear()
            fromV.clear()
            while head[u] != head[v]:
                if dep[head[u]] >= dep[head[v]]:
                    fromU.append((pos[u], pos[head[u]]))
                    u = par[head[u]]
                else:
                    fromV.append((pos[v], pos[head[v]]))
                    v = par[head[v]]
            if dep[u] >= dep[v]:
                fromU.append((pos[u], pos[v]))
            else:
                fromV.append((pos[v], pos[u]))
            k = 0
            for bot, top in fromU:
                k += bot - top + 1
            for bot, top in fromV:
                k += bot - top + 1
            before = 0
            for bot, top in fromU:
                add_range(top, bot, x + d * (before + bot), -d)
                before += bot - top + 1
            before = 0
            for bot, top in fromV:
                add_range(top, bot, x + d * (k - 1 - before - bot), d)
                before += bot - top + 1
    sys.stdout.write("\n".join(map(str, out)) + "\n")


main()
