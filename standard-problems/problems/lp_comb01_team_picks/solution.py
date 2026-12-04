# Python reference for lp_comb01_team_picks (must pass under the judge's x4 time).
# Same tables as solution.cpp: fact up to the largest n asked, invfact built
# backwards from one Fermat power, then C(n, r) per query (0 when r > n).
import sys

MOD = 10**9 + 7


def main() -> None:
    data = sys.stdin.buffer.read().split()
    q = int(data[0])
    nums = list(map(int, data[1:1 + 2 * q]))
    top = max(nums[0::2])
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
        n, r = nums[2 * j], nums[2 * j + 1]
        if r > n:
            out.append(0)
        else:
            out.append(fact[n] * invfact[r] % MOD * invfact[n - r] % MOD)
    sys.stdout.write("\n".join(map(str, out)) + "\n")


main()
