# Reference (Python) for lp_flow02_mentor_match: Dinic on the same four-layer
# network as solution.cpp (S -> mentor c_i -> slot (mentor, department) 1 ->
# student 1 -> T). Edges live in flat lists, edge e and e ^ 1 are a pair. The
# blocking search is iterative with an edge pointer it[u] per point; a point
# that leads nowhere gets level -1 so the phase never enters it again.
import sys
from collections import deque


def main():
    data = sys.stdin.buffer.read().split()
    L, R, G, P = (int(x) for x in data[0:4])
    pos = 4
    c = [0] + [int(x) for x in data[pos:pos + L]]
    pos += L
    dept = [0] + [int(x) for x in data[pos:pos + R]]
    pos += R
    pi = [int(x) for x in data[pos:pos + 2 * P:2]]
    pj = [int(x) for x in data[pos + 1:pos + 2 * P:2]]

    S, T = 0, L + R + 1
    slot = {}
    nxt = L + R + 2
    pslot = []
    for i, j in zip(pi, pj):
        key = i * (G + 1) + dept[j]
        s = slot.get(key)
        if s is None:
            s = nxt
            slot[key] = s
            nxt += 1
        pslot.append(s)
    V = nxt
    to = []
    cap = []
    g = [[] for _ in range(V)]

    def add(u, v, w):
        g[u].append(len(to))
        to.append(v)
        cap.append(w)
        g[v].append(len(to))
        to.append(u)
        cap.append(0)

    for i in range(1, L + 1):
        add(S, i, c[i])
    for key, s in slot.items():
        add(key // (G + 1), s, 1)
    for s, j in zip(pslot, pj):
        add(s, L + j, 1)
    for j in range(1, R + 1):
        add(L + j, T, 1)

    flow = 0
    while True:
        level = [-1] * V
        level[S] = 0
        q = deque([S])
        while q:
            u = q.popleft()
            lu = level[u] + 1
            for e in g[u]:
                if cap[e] > 0 and level[to[e]] < 0:
                    level[to[e]] = lu
                    q.append(to[e])
        if level[T] < 0:
            break
        it = [0] * V
        while True:
            path = []
            u = S
            while u != T:
                gu = g[u]
                i = it[u]
                lu = level[u] + 1
                n = len(gu)
                while i < n:
                    e = gu[i]
                    if cap[e] > 0 and level[to[e]] == lu:
                        break
                    i += 1
                it[u] = i
                if i == n:
                    if not path:
                        break
                    level[u] = -1
                    e = path.pop()
                    u = to[e ^ 1]
                    it[u] += 1
                    continue
                e = gu[i]
                path.append(e)
                u = to[e]
            if u != T:
                break
            f = min(cap[e] for e in path)
            for e in path:
                cap[e] -= f
                cap[e ^ 1] += f
            flow += f
    print(flow)


main()
