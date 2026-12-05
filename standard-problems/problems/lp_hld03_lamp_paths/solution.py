# Python reference for lp_hld03_lamp_paths (must pass under the judge's x4
# time). The same heavy-light decomposition as solution.cpp, with a
# bottom-up lazy segment tree (lit count, pending flip) over the HLD order:
# before touching the nodes of a range, the tags on the paths above its two
# ends are pushed down, and after a flip those paths are recomputed. Path
# operations climb by heads; a subtree flip is the single range
# [pos[u], pos[u] + sz[u] - 1].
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

    # Bottom-up lazy segment tree (lit count, pending flip) over positions 0..n-1.
    LOG = 1
    while (1 << LOG) < n:
        LOG += 1
    size = 1 << LOG
    cnt = [0] * (2 * size)
    ln = [0] * (2 * size)
    lz = [0] * size
    for i in range(n):
        ln[size + i] = 1
    for i in range(size - 1, 0, -1):
        ln[i] = ln[2 * i] + ln[2 * i + 1]

    def push_path(l, r):                      # push every tag above the leaves l and r - 1
        for i in range(LOG, 0, -1):
            if ((l >> i) << i) != l:
                k = l >> i
                if lz[k]:
                    a = 2 * k
                    cnt[a] = ln[a] - cnt[a]
                    cnt[a + 1] = ln[a + 1] - cnt[a + 1]
                    if a < size:
                        lz[a] ^= 1
                        lz[a + 1] ^= 1
                    lz[k] = 0
            if ((r >> i) << i) != r:
                k = (r - 1) >> i
                if lz[k]:
                    a = 2 * k
                    cnt[a] = ln[a] - cnt[a]
                    cnt[a + 1] = ln[a + 1] - cnt[a + 1]
                    if a < size:
                        lz[a] ^= 1
                        lz[a + 1] ^= 1
                    lz[k] = 0

    def flip(l, r):                           # positions [l, r]
        l += size
        r += size + 1
        push_path(l, r)
        l2, r2 = l, r
        while l < r:
            if l & 1:
                cnt[l] = ln[l] - cnt[l]
                if l < size:
                    lz[l] ^= 1
                l += 1
            if r & 1:
                r -= 1
                cnt[r] = ln[r] - cnt[r]
                if r < size:
                    lz[r] ^= 1
            l >>= 1
            r >>= 1
        l, r = l2, r2
        for i in range(1, LOG + 1):
            if ((l >> i) << i) != l:
                k = l >> i
                cnt[k] = cnt[2 * k] + cnt[2 * k + 1]
            if ((r >> i) << i) != r:
                k = (r - 1) >> i
                cnt[k] = cnt[2 * k] + cnt[2 * k + 1]

    def count(l, r):
        l += size
        r += size + 1
        push_path(l, r)
        s = 0
        while l < r:
            if l & 1:
                s += cnt[l]
                l += 1
            if r & 1:
                r -= 1
                s += cnt[r]
            l >>= 1
            r >>= 1
        return s

    out = []
    for _ in range(q):
        t = data[idx]
        u = int(data[idx + 1])
        if t == b"2":
            idx += 2
            flip(pos[u], pos[u] + sz[u] - 1)
            continue
        v = int(data[idx + 2])
        idx += 3
        if t == b"1":
            while head[u] != head[v]:
                if dep[head[u]] < dep[head[v]]:
                    u, v = v, u
                flip(pos[head[u]], pos[u])
                u = par[head[u]]
            if dep[u] > dep[v]:
                u, v = v, u
            flip(pos[u], pos[v])
        else:
            s = 0
            while head[u] != head[v]:
                if dep[head[u]] < dep[head[v]]:
                    u, v = v, u
                s += count(pos[head[u]], pos[u])
                u = par[head[u]]
            if dep[u] > dep[v]:
                u, v = v, u
            s += count(pos[u], pos[v])
            out.append(s)
    sys.stdout.write("\n".join(map(str, out)) + "\n")


main()
