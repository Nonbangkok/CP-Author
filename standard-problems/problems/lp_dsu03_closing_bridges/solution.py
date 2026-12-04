# Python reference for lp_dsu03_closing_bridges (must pass under the judge's x4 time).
# Same as solution.cpp: join every bridge that is never closed, then walk the
# plan backwards, recording the part count before opening each bridge.
# DSU with union by size and path halving in a loop (no recursion).
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, m = int(data[0]), int(data[1])
    eu = [0] + [int(x) for x in data[2:2 + 2 * m:2]]
    ev = [0] + [int(x) for x in data[3:3 + 2 * m:2]]
    q = int(data[2 + 2 * m])
    plan = [int(x) for x in data[3 + 2 * m:3 + 2 * m + q]]
    closed = [False] * (m + 1)
    for e in plan:
        closed[e] = True
    parent = list(range(n + 1))
    size = [1] * (n + 1)
    parts = n

    def unite(a: int, b: int) -> int:
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        while parent[b] != b:
            parent[b] = parent[parent[b]]
            b = parent[b]
        if a == b:
            return 0
        if size[a] < size[b]:
            a, b = b, a
        parent[b] = a
        size[a] += size[b]
        return 1

    for i in range(1, m + 1):
        if not closed[i]:
            parts -= unite(eu[i], ev[i])
    ans = [0] * q
    for j in range(q - 1, -1, -1):
        ans[j] = parts
        e = plan[j]
        parts -= unite(eu[e], ev[e])
    sys.stdout.write("\n".join(map(str, ans)) + "\n")


main()
