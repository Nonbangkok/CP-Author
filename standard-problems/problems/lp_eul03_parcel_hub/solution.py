# Python reference for lp_eul03_parcel_hub (must pass under the judge's x4 time).
# Independent route: BFS from village 1 gives parents and depths; sizes come
# from walking the BFS order backwards; tin is a pre-order built from the BFS
# order (each child block right after its parent). The child of u towards r is
# found by lifting r up depth[r] - depth[u] - 1 levels with binary lifting
# (instead of the binary search on the children's tin of the C++ reference).
# One Fenwick tree over tin. No recursion.
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, q = int(data[0]), int(data[1])
    a = [0] + [int(x) for x in data[2:2 + n]]
    adj = [[] for _ in range(n + 1)]
    for i in range(2, n + 1):
        p = int(data[n + i])
        adj[i].append(p)
        adj[p].append(i)
    par = [0] * (n + 1)
    par[1] = 1
    depth = [0] * (n + 1)
    order = [1]
    seen = [False] * (n + 1)
    seen[1] = True
    for u in order:
        du = depth[u] + 1
        for v in adj[u]:
            if not seen[v]:
                seen[v] = True
                par[v] = u
                depth[v] = du
                order.append(v)
    sz = [1] * (n + 1)
    for v in reversed(order[1:]):
        sz[par[v]] += sz[v]
    tin = [0] * (n + 1)
    tin[1] = 1
    for u in order:
        nxt = tin[u] + 1
        for v in adj[u]:
            if par[v] == u:                # a child (par[1] = 1 is never a neighbour of 1)
                tin[v] = nxt
                nxt += sz[v]
    up = [par]
    for _ in range(max(1, n.bit_length()) - 1):
        prev = up[-1]
        up.append([prev[x] for x in prev])
    t = [0] * (n + 1)
    for v in range(1, n + 1):
        t[tin[v]] += a[v]
    for i in range(1, n + 1):
        j = i + (i & -i)
        if j <= n:
            t[j] += t[i]
    total = sum(a)

    def prefix(i: int) -> int:
        s = 0
        while i:
            s += t[i]
            i &= i - 1
        return s

    out = []
    pos = 1 + 2 * n
    for _ in range(q):
        typ, x, y = data[pos], int(data[pos + 1]), int(data[pos + 2])
        pos += 3
        if typ == b"1":
            d = y - a[x]
            a[x] = y
            total += d
            i = tin[x]
            while i <= n:
                t[i] += d
                i += i & -i
            continue
        r, u = x, y
        if r == u:
            out.append(total)
            continue
        lo = tin[u]
        hi = lo + sz[u] - 1
        if lo < tin[r] <= hi:
            c, k, diff = r, 0, depth[r] - depth[u] - 1
            while diff:
                if diff & 1:
                    c = up[k][c]
                diff >>= 1
                k += 1
            out.append(total - prefix(tin[c] + sz[c] - 1) + prefix(tin[c] - 1))
        else:
            out.append(prefix(hi) - prefix(lo - 1))
    sys.stdout.write("\n".join(map(str, out)) + "\n")


main()
