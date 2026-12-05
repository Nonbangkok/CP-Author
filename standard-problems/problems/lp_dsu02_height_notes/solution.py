# Python reference for lp_dsu02_height_notes (must pass under the judge's x4 time).
# Same weighted DSU as solution.cpp: diff[x] = h[x] - h[parent[x]], find walks
# up summing diff, then a second loop points the path at the root. No recursion.
# top[r] = max over r's group of h[x] - h[r]; query 3 is top[find(u)] - diff[u].
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, q = int(data[0]), int(data[1])
    parent = list(range(n + 1))
    size = [1] * (n + 1)
    diff = [0] * (n + 1)
    top = [0] * (n + 1)

    def find(x: int) -> int:
        root = x
        d = 0
        while parent[root] != root:
            d += diff[root]
            root = parent[root]
        while x != root:
            nxt = parent[x]
            dn = d - diff[x]
            diff[x] = d
            parent[x] = root
            x = nxt
            d = dn
        return root

    out = []
    pos = 2
    for _ in range(q):
        t = data[pos]
        u = int(data[pos + 1])
        if t == b"3":
            pos += 2
            r = find(u)
            out.append(str(top[r] - diff[u]))
            continue
        v = int(data[pos + 2])
        a, b = find(u), find(v)
        if t == b"1":
            w = int(data[pos + 3])
            pos += 4
            if a == b:
                if diff[v] - diff[u] != w:
                    out.append("CONFLICT")
                continue
            root_diff = w - diff[v] + diff[u]
            if size[a] < size[b]:
                parent[a] = b
                diff[a] = -root_diff
                size[b] += size[a]
                if top[a] + diff[a] > top[b]:
                    top[b] = top[a] + diff[a]
            else:
                parent[b] = a
                diff[b] = root_diff
                size[a] += size[b]
                if top[b] + diff[b] > top[a]:
                    top[a] = top[b] + diff[b]
        else:
            pos += 3
            out.append(str(diff[v] - diff[u]) if a == b else "UNKNOWN")
    sys.stdout.write("\n".join(out) + "\n")


main()
