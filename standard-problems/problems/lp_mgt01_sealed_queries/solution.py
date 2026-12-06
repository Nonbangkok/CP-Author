# Python reference for lp_mgt01_sealed_queries (must pass under the judge's x4
# time). A bottom-up merge sort tree: leaves t[n..2n-1], t[v] = the sorted
# union of t[2v] and t[2v+1] (sorted() of two sorted runs is a merge in C).
# Counting and "largest <= x" are both order-free, so the usual bottom-up
# range walk works for any n, not only powers of two. In each node,
# bisect_right(s, x) = how many prices are <= x, and s[p - 1] is the largest
# of them. Each query is decoded with the previous count.
import sys
from bisect import bisect_right


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, q = int(data[0]), int(data[1])
    t: list[list[int]] = [[] for _ in range(2 * n)]
    for i in range(n):
        t[n + i] = [int(data[2 + i])]
    for v in range(n - 1, 0, -1):
        t[v] = sorted(t[2 * v] + t[2 * v + 1])
    out = []
    last = 0
    pos = 2 + n
    for _ in range(q):
        l = (int(data[pos]) ^ last) - 1 + n
        r = (int(data[pos + 1]) ^ last) + n  # half-open [l, r)
        x = int(data[pos + 2]) ^ last
        pos += 3
        cnt = 0
        best = -1
        while l < r:
            if l & 1:
                s = t[l]
                p = bisect_right(s, x)
                if p:
                    cnt += p
                    if s[p - 1] > best:
                        best = s[p - 1]
                l += 1
            if r & 1:
                r -= 1
                s = t[r]
                p = bisect_right(s, x)
                if p:
                    cnt += p
                    if s[p - 1] > best:
                        best = s[p - 1]
            l >>= 1
            r >>= 1
        out.append(f"{cnt} {best}")
        last = cnt
    sys.stdout.write("\n".join(out) + "\n")


main()
