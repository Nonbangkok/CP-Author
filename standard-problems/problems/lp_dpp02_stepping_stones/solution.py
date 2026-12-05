# Python reference for lp_dpp02_stepping_stones (must pass under the judge's x4 time).
# Same window sum as solution.cpp through a running prefix array; no recursion.
import sys

MOD = 1_000_000_007


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, k = int(data[0]), int(data[1])
    s = data[2]
    pre = [0] * (n + 2)
    pre[1] = 1
    last = 0
    good = ord(".")
    for i in range(1, n + 1):
        if s[i] == good:
            last = (pre[i] - pre[i - k if i > k else 0]) % MOD
        else:
            last = 0
        pre[i + 1] = (pre[i] + last) % MOD
    print(last)


main()
