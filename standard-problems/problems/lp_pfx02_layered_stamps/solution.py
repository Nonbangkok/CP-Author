# Python reference for lp_pfx02_layered_stamps (must pass under the judge's x4 time).
import sys
from itertools import accumulate
from operator import add


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, m, k, t = int(data[0]), int(data[1]), int(data[2]), int(data[3])
    d = [[0] * (m + 2) for _ in range(n + 2)]
    pos = 4
    for _ in range(k):
        r1, c1, r2, c2 = int(data[pos]), int(data[pos + 1]), int(data[pos + 2]), int(data[pos + 3])
        pos += 4
        top, bottom = d[r1], d[r2 + 1]
        top[c1] += 1
        top[c2 + 1] -= 1
        bottom[c1] -= 1
        bottom[c2 + 1] += 1
    answer = 0
    above = [0] * (m + 2)
    for i in range(1, n + 1):
        # running sum along the row, then add the finished row above
        above = list(map(add, above, accumulate(d[i])))
        answer += above[1:m + 1].count(t)
    print(answer)


main()
