# Python reference for lp_pst02_kth_lantern (must pass under the judge's x4
# time). The same persistent count trees as solution.cpp: one version per
# prefix over the compressed brightness ranks, nodes in three parallel lists,
# node 0 the empty tree. An insert walks down the old version, then appends
# fresh copies of the path from the bottom up, each sharing its other child.
# A query descends the four roots +r1 -(l1 - 1) +r2 -(l2 - 1) together.
# The key is the previous answer mod 10^6.
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, q = int(data[0]), int(data[1])
    a = [int(x) for x in data[2:2 + n]]
    vals = sorted(set(a))
    rank = {v: i for i, v in enumerate(vals)}
    m = len(vals)
    Lc = [0]
    Rc = [0]
    CN = [0]
    root = [0] * (n + 1)
    for i in range(n):
        pos = rank[a[i]]
        path = []
        node, tl, tr = root[i], 0, m - 1
        while tl < tr:
            tm = (tl + tr) >> 1
            if pos <= tm:
                path.append((node, True))
                node, tr = Lc[node], tm
            else:
                path.append((node, False))
                node, tl = Rc[node], tm + 1
        Lc.append(0)
        Rc.append(0)
        CN.append(CN[node] + 1)
        cur = len(CN) - 1
        for old, went_left in reversed(path):
            if went_left:
                Lc.append(cur)
                Rc.append(Rc[old])
            else:
                Lc.append(Lc[old])
                Rc.append(cur)
            CN.append(CN[old] + 1)
            cur += 1
        root[i + 1] = cur
    out = []
    z = 0
    pos = 2 + n
    for _ in range(q):
        l1 = int(data[pos]) ^ z
        r1 = int(data[pos + 1]) ^ z
        l2 = int(data[pos + 2]) ^ z
        r2 = int(data[pos + 3]) ^ z
        k = int(data[pos + 4]) ^ z
        pos += 5
        A, B, C, D = root[r1], root[l1 - 1], root[r2], root[l2 - 1]
        tl, tr = 0, m - 1
        while tl < tr:
            tm = (tl + tr) >> 1
            left = CN[Lc[A]] - CN[Lc[B]] + CN[Lc[C]] - CN[Lc[D]]
            if k <= left:
                A, B, C, D = Lc[A], Lc[B], Lc[C], Lc[D]
                tr = tm
            else:
                k -= left
                A, B, C, D = Rc[A], Rc[B], Rc[C], Rc[D]
                tl = tm + 1
        ans = vals[tl]
        out.append(ans)
        z = ans % 1000000
    sys.stdout.write("\n".join(map(str, out)) + "\n")


main()
