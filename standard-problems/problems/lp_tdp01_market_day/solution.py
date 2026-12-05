# Python reference for lp_tdp01_market_day (must pass under the judge's x4 time).
# Same two passes as solution.cpp over an iterative DFS order; Python ints do
# not overflow. No recursion.
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    cnt = [0] + [int(x) for x in data[1:1 + n]]
    adj = [[] for _ in range(n + 1)]
    pos = 1 + n
    for _ in range(n - 1):
        u, v, w = int(data[pos]), int(data[pos + 1]), int(data[pos + 2])
        pos += 3
        adj[u].append((v, w))
        adj[v].append((u, w))

    parent = [0] * (n + 1)
    pw = [0] * (n + 1)
    order = []
    st = [1]
    while st:
        u = st.pop()
        order.append(u)
        pu = parent[u]
        for v, w in adj[u]:
            if v != pu:
                parent[v] = u
                pw[v] = w
                st.append(v)

    down = [0] * (n + 1)
    for i in range(n - 1, 0, -1):
        v = order[i]
        p = parent[v]
        cnt[p] += cnt[v]
        down[p] += down[v] + cnt[v] * pw[v]
    total = cnt[1]
    ans = [0] * (n + 1)
    ans[1] = down[1]
    for i in range(1, n):
        v = order[i]
        ans[v] = ans[parent[v]] + pw[v] * (total - 2 * cnt[v])
    sys.stdout.write("\n".join(map(str, ans[1:])) + "\n")


main()
