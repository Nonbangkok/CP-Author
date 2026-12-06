# Python reference for lp_hld01_watchtowers (must pass under the judge's x4
# time). The same heavy-light decomposition as solution.cpp: two explicit-
# stack passes (order/parent/depth/sizes/heavy child, then pos/head with the
# heavy child popped right after its parent), and a bottom-up segment tree of
# (max height, count) in two parallel lists. A question climbs by heads and
# folds each chain range [pos[head], pos[u]] into the running (max, count);
# the fold does not care about the order of the ranges.
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, q = int(data[0]), int(data[1])
    h = [0] + [int(x) for x in data[2:2 + n]]
    idx = 2 + n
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
    cur = 0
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
    size = 1
    while size < n:
        size *= 2
    mx = [0] * (2 * size)
    cn = [0] * (2 * size)
    for v in range(1, n + 1):
        mx[size + pos[v]] = h[v]
        cn[size + pos[v]] = 1
    for i in range(size - 1, 0, -1):
        a, b = mx[2 * i], mx[2 * i + 1]
        if a > b:
            mx[i] = a; cn[i] = cn[2 * i]
        elif a < b:
            mx[i] = b; cn[i] = cn[2 * i + 1]
        else:
            mx[i] = a; cn[i] = cn[2 * i] + cn[2 * i + 1]
    out = []
    for _ in range(q):
        t = data[idx]; u = int(data[idx + 1]); v = int(data[idx + 2]); idx += 3
        if t == b"1":
            i = size + pos[u]
            mx[i] = v
            cn[i] = 1
            i >>= 1
            while i:
                a, b = mx[2 * i], mx[2 * i + 1]
                if a > b:
                    mx[i] = a; cn[i] = cn[2 * i]
                elif a < b:
                    mx[i] = b; cn[i] = cn[2 * i + 1]
                else:
                    mx[i] = a; cn[i] = cn[2 * i] + cn[2 * i + 1]
                i >>= 1
            continue
        best = 0
        cnt = 0
        while True:
            hu, hv = head[u], head[v]
            same = hu == hv
            if same:
                if dep[u] > dep[v]:
                    u, v = v, u
                l, r = pos[u] + size, pos[v] + size + 1
            else:
                if dep[hu] < dep[hv]:
                    u, v = v, u
                    hu = hv
                l, r = pos[hu] + size, pos[u] + size + 1
            while l < r:
                if l & 1:
                    m = mx[l]
                    if m > best:
                        best = m; cnt = cn[l]
                    elif m == best:
                        cnt += cn[l]
                    l += 1
                if r & 1:
                    r -= 1
                    m = mx[r]
                    if m > best:
                        best = m; cnt = cn[r]
                    elif m == best:
                        cnt += cn[r]
                l >>= 1
                r >>= 1
            if same:
                break
            u = par[hu]
        out.append(f"{best} {cnt}")
    sys.stdout.write("\n".join(out) + "\n")


main()
