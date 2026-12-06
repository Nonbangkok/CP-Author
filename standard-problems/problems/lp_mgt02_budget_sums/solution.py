# Python reference for lp_mgt02_budget_sums (must pass under the judge's x4
# time). A bottom-up merge sort tree: leaves t[n..2n-1], t[v] = the sorted
# union of t[2v] and t[2v+1], and ps[v] = its prefix sums with a leading 0.
# A sum is order-free, so the usual bottom-up range walk works for any n. In
# a node, p = bisect_right(s, x) requests are paid in full (ps[v][p]) and the
# other len(s) - p are capped at x. The key is the previous total mod 10^6.
import sys
from bisect import bisect_right
from itertools import accumulate


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, q = int(data[0]), int(data[1])
    t: list[list[int]] = [[] for _ in range(2 * n)]
    for i in range(n):
        t[n + i] = [int(data[2 + i])]
    for v in range(n - 1, 0, -1):
        t[v] = sorted(t[2 * v] + t[2 * v + 1])
    ps = [list(accumulate(s, initial=0)) for s in t]
    out = []
    key = 0
    pos = 2 + n
    for _ in range(q):
        l = (int(data[pos]) ^ key) - 1 + n
        r = (int(data[pos + 1]) ^ key) + n  # half-open [l, r)
        x = int(data[pos + 2]) ^ key
        pos += 3
        total = 0
        while l < r:
            if l & 1:
                s = t[l]
                p = bisect_right(s, x)
                total += ps[l][p] + x * (len(s) - p)
                l += 1
            if r & 1:
                r -= 1
                s = t[r]
                p = bisect_right(s, x)
                total += ps[r][p] + x * (len(s) - p)
            l >>= 1
            r >>= 1
        out.append(total)
        key = total % 1000000
    sys.stdout.write("\n".join(map(str, out)) + "\n")


main()
