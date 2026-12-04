# Python reference for lp_topo02_quest_routes (must pass under the judge's x4 time).
# Kahn's order with a plain list as the queue, then the (best, ways) DP; no recursion.
import sys

MOD = 1_000_000_007


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, m = int(data[0]), int(data[1])
    reward = [0] + list(map(int, data[2:2 + n]))
    base = 2 + n
    adj = [[] for _ in range(n + 1)]
    indeg = [0] * (n + 1)
    for u, v in zip(map(int, data[base:base + 2 * m:2]), map(int, data[base + 1:base + 2 * m:2])):
        adj[u].append(v)
        indeg[v] += 1
    order = [v for v in range(1, n + 1) if indeg[v] == 0]
    for u in order:  # the list grows while we walk it: a queue without deque
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                order.append(v)
    best = [-1] * (n + 1)
    ways = [0] * (n + 1)
    best[1] = reward[1]
    ways[1] = 1
    for u in order:
        bu = best[u]
        if bu < 0:
            continue
        wu = ways[u]
        for v in adj[u]:
            cand = bu + reward[v]
            if cand > best[v]:
                best[v] = cand
                ways[v] = wu
            elif cand == best[v]:
                ways[v] = (ways[v] + wu) % MOD
    print(-1 if best[n] < 0 else f"{best[n]} {ways[n]}")


main()
