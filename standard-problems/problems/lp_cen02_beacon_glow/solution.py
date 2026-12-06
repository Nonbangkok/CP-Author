# Python reference for lp_cen02_beacon_glow (must pass under the judge's x4
# time). The same centroid tree as solution.cpp, built with explicit stacks:
# anc[x] lists (centroid, distance) for every piece that contains x, top
# level first. Per centroid c there are two Fenwick trees in shared flat
# lists (count and sum of keys): A for the lit beacons u of c's piece with
# key p - dist(u, c), B for the same beacons with key p - dist(u, parent
# centroid). A key k sits at position cap + 1 - min(k, cap), so "key >= t"
# is a prefix. A question for v adds A[c] at threshold dist(v, c) + 1 for
# every ancestor c and subtracts B of the next ancestor (v's own child
# piece), which was paired through c along a walk that is not the real path.
import sys


def main():
    data = sys.stdin.buffer.read().split()
    n, q = int(data[0]), int(data[1])
    adj = [[] for _ in range(n + 1)]
    for i in range(2, n + 1):
        p = int(data[i])
        adj[i].append(p)
        adj[p].append(i)
    idx = n + 1
    removed = [False] * (n + 1)
    par = [0] * (n + 1)
    sz = [0] * (n + 1)
    anc = [[] for _ in range(n + 1)]   # list of (centroid, dist) top-down
    comp = [0] * (n + 1)
    offA = [0] * (n + 1)
    offB = [0] * (n + 1)
    used = 0
    st = [1]
    while st:
        s = st.pop()
        order = [s]
        par[s] = 0
        i = 0
        while i < len(order):
            u = order[i]; i += 1
            pu = par[u]
            for v in adj[u]:
                if v != pu and not removed[v]:
                    par[v] = u
                    order.append(v)
        total = len(order)
        for u in order:
            sz[u] = 1
        for u in reversed(order[1:]):
            sz[par[u]] += sz[u]
        c = s
        for u in order:
            big = total - sz[u]
            pu = par[u]
            for v in adj[u]:
                if v != pu and not removed[v] and sz[v] > big:
                    big = sz[v]
            if 2 * big <= total:
                c = u
                break
        comp[c] = total
        offA[c] = used; used += total + 1
        offB[c] = used; used += total + 2
        dist = {c: 0}
        bfs = [c]
        par[c] = 0
        i = 0
        while i < len(bfs):
            u = bfs[i]; i += 1
            du = dist[u]
            anc[u].append((c, du))
            pu = par[u]
            for v in adj[u]:
                if v != pu and not removed[v]:
                    par[v] = u
                    dist[v] = du + 1
                    bfs.append(v)
        removed[c] = True
        for v in adj[c]:
            if not removed[v]:
                st.append(v)
    fc = [0] * (used + 1)
    fs = [0] * (used + 1)
    power = [0] * (n + 1)
    out = []

    def change(u, p, sign):
        al = anc[u]
        prevd = -1
        for c, d in al:
            key = p - d
            if key >= 1:
                cap = comp[c]
                base = offA[c]
                i = cap + 1 - (key if key < cap else cap)
                sk = sign * key
                while i <= cap:
                    fc[base + i] += sign
                    fs[base + i] += sk
                    i += i & -i
            if prevd >= 0:
                key = p - prevd
                if key >= 1:
                    cap = comp[c] + 1
                    base = offB[c]
                    i = cap + 1 - (key if key < cap else cap)
                    sk = sign * key
                    while i <= cap:
                        fc[base + i] += sign
                        fs[base + i] += sk
                        i += i & -i
            prevd = d

    for _ in range(q):
        t = data[idx]
        if t == b"1":
            u = int(data[idx + 1]); p = int(data[idx + 2]); idx += 3
            if power[u]:
                change(u, power[u], -1)
            power[u] = p
            change(u, p, 1)
        elif t == b"2":
            u = int(data[idx + 1]); idx += 2
            if power[u]:
                change(u, power[u], -1)
                power[u] = 0
        else:
            v = int(data[idx + 1]); idx += 2
            al = anc[v]
            L = len(al)
            cnt = 0
            br = 0
            for l in range(L):
                c, d = al[l]
                cap = comp[c]
                base = offA[c]
                i = cap - d
                a = 0; s = 0
                while i > 0:
                    a += fc[base + i]; s += fs[base + i]
                    i -= i & -i
                if l + 1 < L:
                    ch = al[l + 1][0]
                    cap = comp[ch] + 1
                    base = offB[ch]
                    i = cap - d
                    while i > 0:
                        a -= fc[base + i]; s -= fs[base + i]
                        i -= i & -i
                cnt += a
                br += s - d * a
            out.append(f"{cnt} {br}")
    sys.stdout.write("\n".join(out) + "\n")


main()
