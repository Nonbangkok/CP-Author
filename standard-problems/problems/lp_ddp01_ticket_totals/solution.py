# Python reference for lp_ddp01_ticket_totals (must pass under the judge's x4 time).
# Same digit DP as solution.cpp: F(N) = (count, sum mod p) of the x in [0, N]
# with digit sum S, walking N's digits with a tight flag; non-tight states
# (digits left, sum still needed) are memoised and shared by F(R) and F(L - 1).
import sys

MOD = 1_000_000_007


def main() -> None:
    data = sys.stdin.read().split()
    lo, hi, target = int(data[0]), int(data[1]), int(data[2])
    pw = [pow(10, k, MOD) for k in range(20)]
    memo: dict[tuple[int, int], tuple[int, int]] = {}

    def F(n: int) -> tuple[int, int]:
        num = str(n)
        size = len(num)

        def go(i: int, s: int, tight: bool) -> tuple[int, int]:
            k = size - i
            if k == 0:
                return (1 if s == 0 else 0, 0)
            if not tight and (k, s) in memo:
                return memo[(k, s)]
            top = int(num[i]) if tight else 9
            cnt = total = 0
            for d in range(min(top, s) + 1):
                c, t = go(i + 1, s - d, tight and d == top)
                cnt += c
                total = (total + d * pw[k - 1] * c + t) % MOD
            if not tight:
                memo[(k, s)] = (cnt, total)
            return cnt, total

        return go(0, target, True)

    cr, sr = F(hi)
    cl, sl = F(lo - 1)
    print(cr - cl, (sr - sl) % MOD)


main()
