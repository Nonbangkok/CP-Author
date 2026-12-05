# Python reference for lp_comb01_team_picks (must pass under the judge's x4 time).
# Same tables as solution.cpp: fact up to the largest n or r asked, invfact
# built backwards from one Fermat power, then C(n, r) * C(r, s) per query
# (0 when r > n or s > r).
import sys

MOD = 10**9 + 7


def main() -> None:
    data = sys.stdin.buffer.read().split()
    q = int(data[0])
    nums = list(map(int, data[1:1 + 3 * q]))
    top = max(max(nums[0::3]), max(nums[1::3]))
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
        n, r, s = nums[3 * j], nums[3 * j + 1], nums[3 * j + 2]
        if r > n or s > r:
            out.append(0)
        else:
            out.append(fact[n] * invfact[r] % MOD * invfact[n - r] % MOD
                       * fact[r] % MOD * invfact[s] % MOD * invfact[r - s] % MOD)
    sys.stdout.write("\n".join(map(str, out)) + "\n")


main()
