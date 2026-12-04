# Python reference for lp_idp03_last_lantern (must pass under the judge's x4 time).
# Same dp as solution.cpp, by length, with value-0 lanterns at 0 and N + 1.
# rows[l][x] = dp[l][x] and cols[r][x] = dp[x][r], so for the lanterns
# k = l..r the terms dp[l][k-1] and dp[k+1][r] are the slices rows[l][l-1:r]
# and cols[r][l+1:r+2]; the max runs over map(add) in C.
import sys
from operator import add


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    v = [0] + [int(x) for x in data[1:1 + n]] + [0]
    rows = [[0] * (n + 2) for _ in range(n + 2)]
    cols = [[0] * (n + 2) for _ in range(n + 2)]
    for length in range(1, n + 1):
        for l in range(1, n - length + 2):
            r = l + length - 1
            side = v[l - 1] + v[r + 1]
            gain = [x * side for x in v[l:r + 1]]
            best = max(map(add, map(add, rows[l][l - 1:r], cols[r][l + 1:r + 2]), gain))
            rows[l][r] = best
            cols[r][l] = best
    print(rows[1][n])


main()
