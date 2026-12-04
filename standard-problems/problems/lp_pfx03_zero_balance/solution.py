# Python reference for lp_pfx03_zero_balance (must pass under the judge's x4 time).
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, s = int(data[0]), int(data[1])
    seen = {0: 1}  # prefix value -> how many times so far; pre[0] = 0
    pre = 0
    answer = 0
    for token in data[2:2 + n]:
        pre += int(token)
        answer += seen.get(pre - s, 0)
        seen[pre] = seen.get(pre, 0) + 1
    print(answer)


main()
