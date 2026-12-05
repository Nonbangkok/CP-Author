# Python reference for lp_pfx03_zero_balance (must pass under the judge's x4 time).
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, length, s = int(data[0]), int(data[1]), int(data[2])
    pre = [0] * (n + 1)
    total = 0
    for i, token in enumerate(data[3:3 + n], start=1):
        total += int(token)
        pre[i] = total
    seen = {}  # prefix value -> how many usable starts so far
    answer = 0
    for r in range(length, n + 1):
        key = pre[r - length]  # this start just became far enough from r
        seen[key] = seen.get(key, 0) + 1
        answer += seen.get(pre[r] - s, 0)
    print(answer)


main()
