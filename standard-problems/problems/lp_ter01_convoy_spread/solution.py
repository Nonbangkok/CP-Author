# Python reference for lp_ter01_convoy_spread (must pass under the judge's x4 time).
# The spread is convex in t, so binary search for the first t with
# t == T or f(t + 1) >= f(t): that t is the smallest minimiser.
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, last = int(data[0]), int(data[1])
    xs = list(map(int, data[2:2 + 2 * n:2]))
    vs = list(map(int, data[3:3 + 2 * n:2]))
    pairs = list(zip(xs, vs))

    def spread(t: int) -> int:
        pos = [x + v * t for x, v in pairs]
        return max(pos) - min(pos)

    lo, hi = -1, last
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if spread(mid + 1) >= spread(mid):
            hi = mid
        else:
            lo = mid
    print(spread(hi), hi)


main()
