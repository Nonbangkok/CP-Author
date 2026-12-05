# Python reference for lp_idp01_rice_sacks (must pass under the judge's x4 time).
# Same dp as solution.cpp, by length. rows[l][k] = dp[l][k] and
# cols[r][k] = dp[k][r], so the split loop min(dp[l][k] + dp[k+1][r]) runs
# as map(add) over two slices, in C.
import sys
from operator import add


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    pre = [0] * (n + 1)
    for i in range(n):
        pre[i + 1] = pre[i] + int(data[1 + i])
    rows = [[0] * n for _ in range(n)]
    cols = [[0] * n for _ in range(n)]
    for length in range(2, n + 1):
        for l in range(0, n - length + 1):
            r = l + length - 1
            v = min(map(add, rows[l][l:r], cols[r][l + 1:r + 1])) + pre[r + 1] - pre[l]
            rows[l][r] = v
            cols[r][l] = v
    print(rows[0][n - 1])


main()
