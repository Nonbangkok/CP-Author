# Python reference for lp_mo03_twin_sums (must pass under the judge's x4
# time). Mo's algorithm like solution.cpp: partner[i] is the slot of weight
# S - a_i, or slot 0 (always empty) when that weight is outside 1..10^6, so a
# move is one lookup and one increment with no bounds check. Each pointer move
# is a for loop over zipped list slices. Python ints never overflow.
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, q, s = int(data[0]), int(data[1]), int(data[2])
    a = list(map(int, data[3:3 + n]))
    top = max(a)
    partner = [s - x if 1 <= s - x <= top else 0 for x in a]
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
    cnt = [0] * (top + 1)
    ans = [0] * q
    cur = 0
    lo, hi = 0, -1  # current window a[lo..hi]
    for key in keys:
        i = key % q
        l = ls[i]
        r = rs[i]
        if hi < r:
            for x, p in zip(a[hi + 1:r + 1], partner[hi + 1:r + 1]):
                cur += cnt[p]
                cnt[x] += 1
            hi = r
        if lo > l:
            for x, p in zip(a[l:lo], partner[l:lo]):
                cur += cnt[p]
                cnt[x] += 1
            lo = l
        if hi > r:
            for x, p in zip(a[r + 1:hi + 1], partner[r + 1:hi + 1]):
                cnt[x] -= 1
                cur -= cnt[p]
            hi = r
        if lo < l:
            for x, p in zip(a[lo:l], partner[lo:l]):
                cnt[x] -= 1
                cur -= cnt[p]
            lo = l
        ans[i] = cur
    sys.stdout.write("\n".join(map(str, ans)) + "\n")


main()
