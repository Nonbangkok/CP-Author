# Python reference for lp_nt03_divisor_parade (must pass under the judge's x4 time).
import sys
from array import array
from math import isqrt


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    vals = list(map(int, data[1:1 + n]))
    top = max(vals)
    root = isqrt(top)
    small = bytearray([1]) * (root + 1)
    primes = []
    for i in range(2, root + 1):
        if small[i]:
            primes.append(i)
            small[i * i::i] = bytes(len(range(i * i, root + 1, i)))
    # spf[x] = smallest prime factor of x: larger primes write first, smaller ones overwrite
    spf = array("i", range(top + 1))
    for p in reversed(primes):
        start = p * p
        spf[start::p] = array("i", [p]) * len(range(start, top + 1, p))
    out = []
    for x in vals:
        divisors = squares = 1
        while x > 1:
            p = spf[x]
            e = 0
            while x % p == 0:
                x //= p
                e += 1
            divisors *= e + 1
            squares *= e // 2 + 1
        out.append(f"{divisors} {squares}")
    sys.stdout.write("\n".join(out) + "\n")


main()
