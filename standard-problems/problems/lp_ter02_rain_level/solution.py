# Python reference for lp_ter02_rain_level (must pass under the judge's x4 time).
# Same bisection on a float level as solution.cpp, but each test of a level is
# exact and O(log N): the trenches are sorted by h, prefix sums of w, w*h and
# w*h^2 give water(L) = L^2 * W - 2 L * WH + WH2 over the flooded trenches, and
# that is evaluated as a Fraction (a float converts to a Fraction exactly), so
# no rounding error can creep into the comparison with V.
import sys
from bisect import bisect_left
from fractions import Fraction


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, volume = int(data[0]), int(data[1])
    trenches = sorted(zip(map(int, data[2:2 + 2 * n:2]), map(int, data[3:3 + 2 * n:2])))
    heights = [h for h, _ in trenches]
    pw, pwh, pwhh = [0], [0], [0]
    for h, w in trenches:
        pw.append(pw[-1] + w)
        pwh.append(pwh[-1] + w * h)
        pwhh.append(pwhh[-1] + w * h * h)

    def enough(level: float) -> bool:
        k = bisect_left(heights, level)  # trenches with h < level hold water
        x = Fraction(level)
        return x * x * pw[k] - 2 * x * pwh[k] + pwhh[k] >= volume

    lo, hi = 0.0, 2e9
    for _ in range(100):
        mid = (lo + hi) / 2
        if enough(mid):
            hi = mid
        else:
            lo = mid
    print(f"{hi:.3f}")


main()
