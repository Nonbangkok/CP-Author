# Python reference for lp_eul01_lit_rooms (must pass under the judge's x4 time).
# Independent route: BFS order gives the parents first; sizes come from walking
# it backwards; tin comes from an iterative pre-order that places each child
# block right after its parent (child i starts at tin[parent] + 1 + the sizes
# of the siblings before it). One Fenwick tree per quantity over tin.
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, q = int(data[0]), int(data[1])
    w = [0] + [int(x) for x in data[2:2 + n]]
    par = [0, 0] + [int(x) for x in data[2 + n:1 + 2 * n]]
    child = [[] for _ in range(n + 1)]
    for i in range(2, n + 1):
        child[par[i]].append(i)
    order = [1]
    for u in order:
        order.extend(child[u])
    sz = [1] * (n + 1)
    for v in reversed(order[1:]):
        sz[par[v]] += sz[v]
    tin = [0] * (n + 1)
    tin[1] = 1
    for u in order:                      # parents before children
        nxt = tin[u] + 1
        for v in child[u]:
            tin[v] = nxt
            nxt += sz[v]
    tc = [0] * (n + 1)
    ts = [0] * (n + 1)
    for v in range(1, n + 1):
        i = tin[v]
        tc[i] += 1
        ts[i] += w[v]
    for i in range(1, n + 1):            # O(N) build
        j = i + (i & -i)
        if j <= n:
            tc[j] += tc[i]
            ts[j] += ts[i]
    on = [True] * (n + 1)
    out = []
    pos = 1 + 2 * n
    for _ in range(q):
        typ = data[pos]
        u = int(data[pos + 1])
        if typ == b"1":
            x = int(data[pos + 2])
            pos += 3
            if on[u]:
                d = x - w[u]
                i = tin[u]
                while i <= n:
                    ts[i] += d
                    i += i & -i
            w[u] = x
        elif typ == b"2":
            pos += 2
            if on[u]:
                dc, ds = -1, -w[u]
            else:
                dc, ds = 1, w[u]
            on[u] = not on[u]
            i = tin[u]
            while i <= n:
                tc[i] += dc
                ts[i] += ds
                i += i & -i
        else:
            pos += 2
            c = s = 0
            i = tin[u] + sz[u] - 1
            while i:
                c += tc[i]
                s += ts[i]
                i &= i - 1
            i = tin[u] - 1
            while i:
                c -= tc[i]
                s -= ts[i]
                i &= i - 1
            out.append(f"{c} {s}")
    sys.stdout.write("\n".join(out) + "\n")


main()
