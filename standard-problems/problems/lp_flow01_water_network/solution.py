# Reference (Python) for lp_flow01_water_network: Dinic on the split graph,
# same model as solution.cpp. Edges live in flat lists (to, cap), edge i and
# i ^ 1 are a pair. The blocking search is iterative: a stack of points on the
# current path, each with its own edge pointer it[u].
import sys
from collections import deque


def main():
    data = sys.stdin.buffer.read().split()
    pos = 0
    n, m, k, h = (int(x) for x in data[0:4])
    pos = 4
    V = 2 * n + 2
    S, T = 0, 2 * n + 1
    to = []
    cap = []
    g = [[] for _ in range(V)]

    def add(u, v, c):
        g[u].append(len(to))
        to.append(v)
        cap.append(c)
        g[v].append(len(to))
        to.append(u)
        cap.append(0)

    for v in range(1, n + 1):
        add(v, v + n, int(data[pos]))
        pos += 1
    for _ in range(k):
        x, a = int(data[pos]), int(data[pos + 1])
        pos += 2
        add(S, x, a)
    for _ in range(h):
        y, d = int(data[pos]), int(data[pos + 1])
        pos += 2
        add(y + n, T, d)
    for _ in range(m):
        u, v, c = int(data[pos]), int(data[pos + 1]), int(data[pos + 2])
        pos += 3
        add(u + n, v, c)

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
            # find one path S -> T in the level graph, iteratively
            path = []          # edge ids on the current path
            u = S
            while u != T:
                gu = g[u]
                i = it[u]
                lu = level[u] + 1
                while i < len(gu):
                    e = gu[i]
                    if cap[e] > 0 and level[to[e]] == lu:
                        break
                    i += 1
                it[u] = i
                if i == len(gu):
                    if not path:
                        break
                    level[u] = -1           # dead end: never enter u again this phase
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
