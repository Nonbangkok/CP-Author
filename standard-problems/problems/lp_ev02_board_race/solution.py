# Python reference for lp_ev02_board_race (must pass under the judge's x4 time).
# Independent route from solution.cpp: count tries instead of solving for E[0].
# One "try" starts at square 0 and ends on square N or with a roll past it.
# h[i] = chance that one try steps on square i: h[0] = 1 and
# h[i] = (h[i-K] + ... + h[i-1]) / K, a forward sliding window. A try succeeds
# with chance h[N], so the expected number of tries is 1 / h[N], and one try
# rolls once on every square i < N it steps on, h[0] + ... + h[N-1] rolls on
# average. By Wald's identity the answer is (h[0] + ... + h[N-1]) / h[N].
import sys

MOD = 1_000_000_007


def main() -> None:
    n, k = map(int, sys.stdin.buffer.read().split())
    inv_k = pow(k, MOD - 2, MOD)
    h = [0] * (n + 1)
    h[0] = 1
    window = 1          # h[i-K] + ... + h[i-1]
    total = 1           # h[0] + ... + h[i-1]
    for i in range(1, n + 1):
        v = window * inv_k % MOD
        h[i] = v
        if i < n:
            total += v
        window += v
        if i >= k:
            window -= h[i - k]
        window %= MOD
    print(total % MOD * pow(h[n], MOD - 2, MOD) % MOD)


main()
