# Python reference for lp_mo01_expiry_patrol (must pass under the judge's x4
# time). Same sorted blocks of e_j = d_j - j as solution.cpp (a carton is
# expired on its check day iff e_j < t - l), with the heavy loops pushed into
# C: bisect counts a full block, map() runs bisect over all full blocks of a
# patrol, a list comprehension scans the partial blocks, and a restock is
# del + insort on the block's sorted list. A block of 400 balances the
# per-block bisect calls against the per-slot scan in CPython.
import sys
from bisect import bisect_left, insort
from itertools import repeat

B = 400


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, q = int(data[0]), int(data[1])
    e = [int(x) - j for j, x in enumerate(data[2:2 + n], start=1)]  # 0-based list, slot j + 1
    blocks = [sorted(e[s:s + B]) for s in range(0, n, B)]
    out = []
    pos = 2 + n
    for _ in range(q):
        if data[pos] == b"1":
            i = int(data[pos + 1])
            v = int(data[pos + 2]) - i
            pos += 3
            i -= 1
            blk = blocks[i // B]
            del blk[bisect_left(blk, e[i])]
            insort(blk, v)
            e[i] = v
        else:
            l = int(data[pos + 1])
            r = int(data[pos + 2])          # 0-based end, exclusive
            k = int(data[pos + 3]) - l      # expired  <=>  e_j < t - l
            pos += 4
            l -= 1                          # 0-based start
            first = l // B + 1              # first full block
            last = r // B                   # one past the last full block
            if first > last:                # l and r in the same block
                out.append(len([x for x in e[l:r] if x < k]))
            else:
                c = len([x for x in e[l:first * B] if x < k])
                c += len([x for x in e[last * B:r] if x < k])
                c += sum(map(bisect_left, blocks[first:last], repeat(k)))
                out.append(c)
    sys.stdout.write("\n".join(map(str, out)) + "\n")


main()
