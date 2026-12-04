# Python reference for lp_dpp03_dice_totals (must pass under the judge's x4 time).
# Same two rows as solution.cpp: prefix sums of the previous row with
# itertools.accumulate, then every new value as one difference of two prefixes,
# built row by row with a list comprehension (no per-cell Python loop body).
import sys
from itertools import accumulate

MOD = 1_000_000_007


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, total = int(data[0]), int(data[1])
    faces = list(map(int, data[2:2 + n]))
    cur = [1] + [0] * total
    for f in faces:
        pre = [0]
        pre.extend(accumulate(cur))  # pre[t] = cur[0] + ... + cur[t - 1], no mod needed in Python
        # next[s] = pre[s] - pre[max(0, s - f)] for s >= 1, next[0] = 0:
        # s <= f takes the whole prefix, s > f the window pre[s] - pre[s - f]
        low = min(f, total)
        cur = [0] + [x % MOD for x in pre[1:low + 1]]
        cur += [(a - b) % MOD for a, b in zip(pre[low + 1:total + 1], pre[1:total + 1 - f])]
    print(cur[total])


main()
