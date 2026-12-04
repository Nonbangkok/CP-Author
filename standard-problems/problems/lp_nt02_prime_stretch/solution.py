# Python reference for lp_nt02_prime_stretch (must pass under the judge's x4 time).
import sys
from array import array
from itertools import accumulate
from math import isqrt


def main() -> None:
    data = sys.stdin.buffer.read().split()
    q = int(data[0])
    nums = list(map(int, data[1:1 + 2 * q]))
    top = max(nums)
    prime = bytearray([1]) * (top + 1)
    prime[0] = 0
    prime[1] = 0
    for i in range(2, isqrt(top) + 1):
        if prime[i]:
            prime[i * i::i] = bytes(len(range(i * i, top + 1, i)))
    cnt = array("i", accumulate(prime))  # cnt[x] = number of primes <= x
    out = []
    for k in range(q):
        l, r = nums[2 * k], nums[2 * k + 1]
        out.append(cnt[r] - cnt[l - 1])
    sys.stdout.write("\n".join(map(str, out)) + "\n")


main()
