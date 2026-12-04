# Python reference for lp_dpp01_rising_skyline (must pass under the judge's x4 time).
# Same tails array as solution.cpp; bisect_left is lower_bound (strictly increasing).
import sys
from bisect import bisect_left


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    tails: list[int] = []
    append = tails.append
    for x in map(int, data[1:1 + n]):
        k = bisect_left(tails, x)
        if k == len(tails):
            append(x)
        else:
            tails[k] = x
    print(len(tails))


main()
