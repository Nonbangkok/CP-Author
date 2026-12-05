# Python reference for lp_pst01_save_slots (must pass under the judge's x4
# time). The same persistent (max, count) segment tree as solution.cpp, with
# the nodes in four parallel lists. An update walks down save v's tree to the
# slot, then appends a fresh leaf and fresh copies of the path's nodes from
# the bottom up, each sharing its other child with save v. A query is an
# explicit-stack walk over the nodes that cover [l, r] (max + count does not
# care about the order). Every operation is decoded with z = max + count of
# the last type-2 answer, and v is taken modulo the number of saves so far.
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, q = int(data[0]), int(data[1])
    a = [0] + [int(x) for x in data[2:2 + n]]
    Lc: list[int] = []
    Rc: list[int] = []
    MX: list[int] = []
    CN: list[int] = []

    def build(tl: int, tr: int) -> int:
        if tl == tr:
            Lc.append(0)
            Rc.append(0)
            MX.append(a[tl])
            CN.append(1)
            return len(MX) - 1
        tm = (tl + tr) // 2
        l = build(tl, tm)
        r = build(tm + 1, tr)
        ml, mr = MX[l], MX[r]
        if ml > mr:
            m, c = ml, CN[l]
        elif ml < mr:
            m, c = mr, CN[r]
        else:
            m, c = ml, CN[l] + CN[r]
        Lc.append(l)
        Rc.append(r)
        MX.append(m)
        CN.append(c)
        return len(MX) - 1

    root = [build(1, n)]
    out = []
    z = 0
    pos = 2 + n
    for _ in range(q):
        t = data[pos]
        v = (int(data[pos + 1]) ^ z) % len(root)
        p2 = int(data[pos + 2]) ^ z
        p3 = int(data[pos + 3]) ^ z
        pos += 4
        if t == b"1":
            path = []
            node, tl, tr = root[v], 1, n
            while tl < tr:
                tm = (tl + tr) >> 1
                if p2 <= tm:
                    path.append((node, True))
                    node, tr = Lc[node], tm
                else:
                    path.append((node, False))
                    node, tl = Rc[node], tm + 1
            Lc.append(0)
            Rc.append(0)
            MX.append(p3)
            CN.append(1)
            cur = len(MX) - 1
            for old, went_left in reversed(path):
                if went_left:
                    l, r = cur, Rc[old]
                else:
                    l, r = Lc[old], cur
                ml, mr = MX[l], MX[r]
                if ml > mr:
                    m, c = ml, CN[l]
                elif ml < mr:
                    m, c = mr, CN[r]
                else:
                    m, c = ml, CN[l] + CN[r]
                Lc.append(l)
                Rc.append(r)
                MX.append(m)
                CN.append(c)
                cur += 1
            root.append(cur)
        else:
            best = cnt = 0
            stack = [(root[v], 1, n)]
            while stack:
                node, tl, tr = stack.pop()
                if p2 <= tl and tr <= p3:
                    m = MX[node]
                    if m > best:
                        best, cnt = m, CN[node]
                    elif m == best:
                        cnt += CN[node]
                    continue
                tm = (tl + tr) >> 1
                if p2 <= tm:
                    stack.append((Lc[node], tl, tm))
                if p3 > tm:
                    stack.append((Rc[node], tm + 1, tr))
            out.append(f"{best} {cnt}")
            z = best + cnt
    sys.stdout.write("\n".join(out) + "\n")


main()
