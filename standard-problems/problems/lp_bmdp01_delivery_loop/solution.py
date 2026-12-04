# Python reference for lp_bmdp01_delivery_loop (must pass under the judge's x4 time).
# Same dp[mask][last] as solution.cpp, but shop 0 is left out of the mask: mask
# is the set of shops 1..N-1 already visited, so there are 2^(N-1) masks.
# For every reachable (mask, last) the relaxation over the next shop is one
# loop over the shops not yet in mask.
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    d = [list(map(int, data[1 + i * n:1 + (i + 1) * n])) for i in range(n)]
    m = n - 1                      # shops 1..n-1 become bits 0..m-1
    INF = float("inf")
    full = (1 << m) - 1
    dp = [[INF] * m for _ in range(1 << m)]
    for j in range(m):
        dp[1 << j][j] = d[0][j + 1]
    for mask in range(1, full + 1):
        row = dp[mask]
        free = [j for j in range(m) if not mask >> j & 1]
        if not free:
            continue
        for last in range(m):
            cur = row[last]
            if cur == INF:
                continue
            dl = d[last + 1]
            for j in free:
                v = cur + dl[j + 1]
                nrow = dp[mask | (1 << j)]
                if v < nrow[j]:
                    nrow[j] = v
    print(min(dp[full][j] + d[j + 1][0] for j in range(m)))


main()
