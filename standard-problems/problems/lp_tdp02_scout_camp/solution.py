# Python reference for lp_tdp02_scout_camp (must pass under the judge's x4 time).
# Same size-bounded subtree knapsack as solution.cpp; for each size x of the
# parent's table the inner loop over the child's sizes is one slice update
# (map(max) runs in C). BFS order, no recursion.
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, k = int(data[0]), int(data[1])
    a = [0] + [int(x) for x in data[2:2 + n]]
    par = [0, 0] + [int(x) for x in data[2 + n:2 + n + n - 1]]
    children = [[] for _ in range(n + 1)]
    for i in range(2, n + 1):
        children[par[i]].append(i)
    order = [1]
    for u in order:
        order.extend(children[u])

    neg = -(10**30)
    best = [None] + [[0, a[v]] for v in range(1, n + 1)]
    for i in range(n - 1, 0, -1):
        c = order[i]
        p = par[c]
        A = best[p]
        B = best[c]
        sa = len(A) - 1
        sb = len(B) - 1
        size = min(sa + sb, k)
        merged = A + [neg] * (size - sa)
        for x in range(1, sa + 1):
            lim = min(sb, k - x)
            if lim <= 0:
                break
            ax = A[x]
            merged[x + 1:x + lim + 1] = map(max, merged[x + 1:x + lim + 1], [ax + b for b in B[1:lim + 1]])
        best[p] = merged
        best[c] = None
    print(best[1][k])


main()
