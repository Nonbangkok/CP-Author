# Python reference for lp_ev02_board_race (must pass under the judge's x4 time).
# Independent route from solution.cpp: count tries instead of solving for E[0].
# One "try" starts at square 0 and ends on square N or with a roll more than D
# past it. On square i, s_i = min(D, K - min(K, N - i)) faces keep the token
# there, so a visit to i costs K / (K - s_i) rolls on average, and the roll that
# finally leaves is uniform over the other K - s_i faces. With
#   h[i] = chance that one try visits square i, h[0] = 1,
#   g[i] = h[i] / (K - s_i),
#   h[i] = g[i-K] + ... + g[i-1]  (a forward sliding window),
# a try succeeds with chance h[N] and rolls K * (g[0] + ... + g[N-1]) times on
# average. By Wald's identity the answer is K * (g[0] + ... + g[N-1]) / h[N].
import sys

MOD = 1_000_000_007


def main() -> None:
    n, k, d = map(int, sys.stdin.buffer.read().split())
    inv = [0, 1] + [0] * (k - 1)
    for v in range(2, k + 1):
        inv[v] = (MOD - MOD // v) * inv[MOD % v] % MOD
    g = [0] * n
    window = 0          # g[i-K] + ... + g[i-1]
    total = 0           # g[0] + ... + g[i-1]
    h = 1
    for i in range(n + 1):
        if i > 0:
            h = window
        if i == n:
            break
        stay = min(d, k - min(k, n - i))
        v = h * inv[k - stay] % MOD
        g[i] = v
        total += v
        window += v
        if i >= k:
            window -= g[i - k]
        window %= MOD
    print(k * (total % MOD) % MOD * pow(h, MOD - 2, MOD) % MOD)


main()
