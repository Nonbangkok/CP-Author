# Python reference for lp_scc03_club_slots (must pass under the judge's x4 time).
# Independent route from solution.cpp: the implication graph of all m rules is
# built once, every node keeping its edges in rule order with the rule's
# number beside them; a check for the first k rules cuts each list with a
# bisect instead of rebuilding. Each check is Tarjan's low-link, iterative,
# stopping at the first component that holds both slots of one club.
import sys
from bisect import bisect_left


def main() -> None:
    data = sys.stdin.buffer.read().split()
    t = int(data[0])
    pos = 1
    out = []
    for _ in range(t):
        n, m = int(data[pos]), int(data[pos + 1])
        pos += 2
        V = 2 * n
        adj = [[] for _ in range(V)]
        rid = [[] for _ in range(V)]
        for i in range(m):
            a = 2 * (int(data[pos]) - 1) + (data[pos + 1] == b"B")
            b = 2 * (int(data[pos + 2]) - 1) + (data[pos + 3] == b"B")
            pos += 4
            adj[a ^ 1].append(b)
            rid[a ^ 1].append(i)
            adj[b ^ 1].append(a)
            rid[b ^ 1].append(i)

        def can_hold(k: int) -> bool:
            cnt = [bisect_left(r, k) for r in rid]
            index = [0] * V
            low = [0] * V
            comp = [-1] * V
            it = [0] * V
            tstack = []
            counter = 0
            c = 0
            for s in range(V):
                if index[s]:
                    continue
                counter += 1
                index[s] = low[s] = counter
                tstack.append(s)
                call = [s]
                while call:
                    u = call[-1]
                    i = it[u]
                    if i < cnt[u]:
                        it[u] = i + 1
                        v = adj[u][i]
                        if not index[v]:
                            counter += 1
                            index[v] = low[v] = counter
                            tstack.append(v)
                            call.append(v)
                        elif comp[v] == -1 and index[v] < low[u]:
                            low[u] = index[v]
                    else:
                        call.pop()
                        lu = low[u]
                        if call:
                            p = call[-1]
                            if lu < low[p]:
                                low[p] = lu
                        if lu == index[u]:
                            while True:
                                w = tstack.pop()
                                comp[w] = c
                                if comp[w ^ 1] == c:
                                    return False
                                if w == u:
                                    break
                            c += 1
            return True

        lo, hi = 0, m
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if can_hold(mid):
                lo = mid
            else:
                hi = mid - 1
        out.append(lo)
    sys.stdout.write("\n".join(map(str, out)) + "\n")


main()
