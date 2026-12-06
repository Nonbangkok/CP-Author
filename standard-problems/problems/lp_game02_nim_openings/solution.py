# Python reference for lp_game02_nim_openings (must pass under the judge's x4 time).
# Independent route from solution.cpp: the per-bit counts are updated by peeling
# set bits off the old and the new value (v & -v), not by scanning all 30 bits.
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, q = int(data[0]), int(data[1])
    a = [0] + [int(v) for v in data[2:2 + n]]
    cnt = [0] * 31
    x = 0
    for v in a[1:]:
        x ^= v
        while v:
            low = v & -v
            cnt[low.bit_length() - 1] += 1
            v ^= low
    out = [cnt[x.bit_length() - 1] if x else 0]
    pos = 2 + n
    for _ in range(q):
        i = int(data[pos])
        v = int(data[pos + 1])
        pos += 2
        old = a[i]
        a[i] = v
        x ^= old ^ v
        diff = old & ~v                       # bits the pile loses
        while diff:
            low = diff & -diff
            cnt[low.bit_length() - 1] -= 1
            diff ^= low
        diff = v & ~old                       # bits the pile gains
        while diff:
            low = diff & -diff
            cnt[low.bit_length() - 1] += 1
            diff ^= low
        out.append(cnt[x.bit_length() - 1] if x else 0)
    sys.stdout.write("\n".join(map(str, out)) + "\n")


main()
