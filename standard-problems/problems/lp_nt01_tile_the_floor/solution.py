# Python reference for lp_nt01_tile_the_floor (must pass under the judge's x4 time).
import sys
from math import gcd


def main() -> None:
    data = sys.stdin.buffer.read().split()
    q = int(data[0])
    out = []
    for k in range(q):
        a, b = int(data[1 + 2 * k]), int(data[2 + 2 * k])
        g = gcd(a, b)
        out.append(f"{g} {a // g * b}")
    sys.stdout.write("\n".join(out) + "\n")


main()
