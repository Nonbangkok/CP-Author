# Python reference for lp_comb02_candy_shares (must pass under the judge's x4 time).
# Same formula as solution.cpp: 0 when K * L > N, else C(N - K*L + K - 1, K - 1)
# from fact / invfact tables up to the largest top asked.
import sys

MOD = 10**9 + 7


def main() -> None:
    data = sys.stdin.buffer.read().split()
    q = int(data[0])
    nums = list(map(int, data[1:1 + 3 * q]))
    tops = []
    top = 1
    for j in range(q):
        n, k, l = nums[3 * j], nums[3 * j + 1], nums[3 * j + 2]
        if k * l > n:
            tops.append(-1)
        else:
            m = n - k * l
            tops.append(m)
            top = max(top, m + k - 1)
    fact = [1] * (top + 1)
    f = 1
    for i in range(1, top + 1):
        f = f * i % MOD
        fact[i] = f
    invfact = [1] * (top + 1)
    v = pow(fact[top], MOD - 2, MOD)
    for i in range(top, 0, -1):
        invfact[i] = v
        v = v * i % MOD
    invfact[0] = v
    out = []
    for j in range(q):
        m = tops[j]
        if m < 0:
            out.append(0)
        else:
            k = nums[3 * j + 1]
            out.append(fact[m + k - 1] * invfact[k - 1] % MOD * invfact[m] % MOD)
    sys.stdout.write("\n".join(map(str, out)) + "\n")


main()
