# Python reference for lp_comb03_full_palette (must pass under the judge's x4 time).
# Same inclusion-exclusion as solution.cpp: sum (-1)^j C(K, j) (K + W - j)^N mod p,
# with C(K, j) built term by term as C(K, j - 1) * (K - j + 1) / j, using the
# inverses of 1..K from one table (inv[i] = -(p // i) * inv[p % i]).
import sys

MOD = 10**9 + 7


def main() -> None:
    n, k, w = map(int, sys.stdin.buffer.read().split()[:3])
    inv = [0] * (k + 2)
    inv[1] = 1
    for i in range(2, k + 1):
        inv[i] = (MOD - (MOD // i) * inv[MOD % i] % MOD) % MOD
    answer = 0
    ways = 1  # C(K, 0)
    for j in range(k + 1):
        term = ways * pow(k + w - j, n, MOD) % MOD
        answer = answer - term if j & 1 else answer + term
        if j < k:
            ways = ways * (k - j) % MOD * inv[j + 1] % MOD
    sys.stdout.write(f"{answer % MOD}\n")


main()
