# Python reference for lp_bmdp03_study_groups (must pass under the judge's x4 time).
# Same dp as solution.cpp: score[g] built from g without its lowest member,
# then dp[mask] = max over groups g = low | t (t a submask of the rest of
# mask, popcount(g) <= G) of score[g] + dp[mask ^ g].
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, cap = int(data[0]), int(data[1])
    s = [list(map(int, data[2 + i * n:2 + (i + 1) * n])) for i in range(n)]
    size = 1 << n
    score = [0] * size
    pc = [0] * size
    for g in range(1, size):
        low = (g & -g).bit_length() - 1
        rest = g & (g - 1)
        pc[g] = pc[rest] + 1
        row = s[low]
        add = 0
        r = rest
        while r:
            b = r & -r
            add += row[b.bit_length() - 1]
            r ^= b
        score[g] = score[rest] + add
    dp = [0] * size
    for mask in range(1, size):
        low = mask & -mask
        rest = mask ^ low
        best = score[low] + dp[rest]          # mask's lowest student alone
        t = rest
        while t:
            g = t | low
            if pc[g] <= cap:
                v = score[g] + dp[mask ^ g]
                if v > best:
                    best = v
            t = (t - 1) & rest
        dp[mask] = best
    print(dp[size - 1])


main()
