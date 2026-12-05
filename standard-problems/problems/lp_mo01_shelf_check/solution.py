# Python reference for lp_mo01_shelf_check (must pass under the judge's x4
# time). Same sorted blocks as solution.cpp, with the heavy loops pushed into
# C: bisect counts a full block, map() runs bisect over all full blocks of a
# check, a list comprehension scans the partial blocks, and a replacement is
# del + insort on the block's sorted list. A block of 400 balances the
# per-block bisect calls against the per-slot scan in CPython.
import sys
from bisect import bisect_left, bisect_right, insort
from itertools import repeat

B = 400


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, q = int(data[0]), int(data[1])
    a = list(map(int, data[2:2 + n]))
    blocks = [sorted(a[s:s + B]) for s in range(0, n, B)]
    out = []
    pos = 2 + n
    for _ in range(q):
        if data[pos] == b"1":
            i = int(data[pos + 1]) - 1
            x = int(data[pos + 2])
            pos += 3
            blk = blocks[i // B]
            del blk[bisect_left(blk, a[i])]
            insort(blk, x)
            a[i] = x
        else:
            l = int(data[pos + 1]) - 1      # 0-based start
            r = int(data[pos + 2])          # 0-based end, exclusive
            k = int(data[pos + 3])
            pos += 4
            first = l // B + 1              # first full block
            last = r // B                   # one past the last full block
            if first > last:                # l and r in the same block
                out.append(len([x for x in a[l:r] if x <= k]))
            else:
                c = len([x for x in a[l:first * B] if x <= k])
                c += len([x for x in a[last * B:r] if x <= k])
                c += sum(map(bisect_right, blocks[first:last], repeat(k)))
                out.append(c)
    sys.stdout.write("\n".join(map(str, out)) + "\n")


main()
