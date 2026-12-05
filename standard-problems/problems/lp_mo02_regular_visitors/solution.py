# Python reference for lp_mo02_regular_visitors (must pass under the judge's
# x4 time). Mo's algorithm like solution.cpp. Queries are sorted through one
# integer key per query (block, r or n - r for odd blocks, index), and every
# pointer move is a plain for loop over a list slice, which is far faster in
# CPython than a while loop that steps an index.
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, q, k = int(data[0]), int(data[1]), int(data[2])
    a = list(map(int, data[3:3 + n]))
    qs = data[3 + n:3 + n + 2 * q]
    ls = [int(x) - 1 for x in qs[0::2]]
    rs = [int(x) - 1 for x in qs[1::2]]
    b = max(1, int(n / q ** 0.5))
    keys = []
    for i in range(q):
        blk = ls[i] // b
        r = rs[i] if blk % 2 == 0 else n - rs[i]
        keys.append((blk * (n + 1) + r) * q + i)
    keys.sort()
    cnt = [0] * (max(a) + 1)
    ans = [0] * q
    cur = 0
    lo, hi = 0, -1  # current window a[lo..hi]
    for key in keys:
        i = key % q
        l = ls[i]
        r = rs[i]
        if hi < r:
            for x in a[hi + 1:r + 1]:
                c = cnt[x] + 1
                cnt[x] = c
                if c == k:
                    cur += 1
            hi = r
        if lo > l:
            for x in a[l:lo]:
                c = cnt[x] + 1
                cnt[x] = c
                if c == k:
                    cur += 1
            lo = l
        if hi > r:
            for x in a[r + 1:hi + 1]:
                c = cnt[x]
                cnt[x] = c - 1
                if c == k:
                    cur -= 1
            hi = r
        if lo < l:
            for x in a[lo:l]:
                c = cnt[x]
                cnt[x] = c - 1
                if c == k:
                    cur -= 1
            lo = l
        ans[i] = cur
    sys.stdout.write("\n".join(map(str, ans)) + "\n")


main()
