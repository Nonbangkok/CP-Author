# Python reference for lp_bmdp02_shift_roster (must pass under the judge's x4 time).
# Same dp[mask] as solution.cpp, pulled instead of pushed: the last person
# placed in mask is popcount(mask) - 1, and they took one of the shifts in
# mask. Masks are grouped by popcount so each group shares one cost row.
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    c = [list(map(int, data[1 + i * n:1 + (i + 1) * n])) for i in range(n)]
    by_count: list[list[int]] = [[] for _ in range(n + 1)]
    for mask in range(1 << n):
        by_count[bin(mask).count("1")].append(mask)
    bits = [1 << j for j in range(n)]
    dp = [0] * (1 << n)
    for k in range(1, n + 1):
        row = c[k - 1]                 # person k-1 takes one shift of mask
        pairs = list(zip(bits, row))
        for mask in by_count[k]:
            dp[mask] = min([dp[mask ^ b] + cost for b, cost in pairs if mask & b])
    print(dp[(1 << n) - 1])


main()
