# Reference (Python) for lp_flow03_festival_booths: the same min cut as
# solution.cpp (S -> booth p_i or INF if mandatory, booth -> tool INF,
# tool a -> tool b INF, tool -> T c_j; answer = sum p - min cut), with an
# iterative Dinic: flat edge lists, edge e and e ^ 1 are a pair, a pointer
# it[u] per point, and a dead end gets level -1 for the rest of the phase.
import sys
from collections import deque


def main():
    data = sys.stdin.buffer.read().split()
    B, TT, Q = int(data[0]), int(data[1]), int(data[2])
    pos = 3
    p = [int(x) for x in data[pos:pos + B]]
    pos += B
    c = [int(x) for x in data[pos:pos + TT]]
    pos += TT
    INF = sum(p) + sum(c) + 1

    V = B + TT + 2
    S, T = 0, B + TT + 1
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

    for i in range(1, B + 1):
        mandatory, k = int(data[pos]), int(data[pos + 1])
        pos += 2
        add(S, i, INF if mandatory else p[i - 1])
        for x in range(k):
            add(i, B + int(data[pos + x]), INF)
        pos += k
    for j in range(1, TT + 1):
        add(B + j, T, c[j - 1])
    for _ in range(Q):
        a, b = int(data[pos]), int(data[pos + 1])
        pos += 2
        add(B + a, B + b, INF)

    cut = 0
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
            cut += f
    print(sum(p) - cut)


main()
