# Python reference for lp_spt01_peak_finder (must pass under the judge's x4
# time). Each post becomes one integer key h << 18 | (2^18 - 1 - i): a larger
# key means a higher post, and on equal heights a smaller index. So the
# leftmost maximum is the plain max() of the keys, and each sparse-table level
# is one map(max, ...) over the level below. N <= 2*10^5 < 2^18.
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, q = int(data[0]), int(data[1])
    sh = 18
    mask = (1 << sh) - 1
    table = [[int(x) << sh | (mask - i) for i, x in enumerate(data[2:2 + n])]]
    j = 1
    while 2 * j <= n:
        prev = table[-1]
        table.append(list(map(max, prev[:n - 2 * j + 1], prev[j:n - j + 1])))
        j *= 2
    out = []
    it = iter(data[2 + n:2 + n + 2 * q])
    for ls, rs in zip(it, it):
        l = int(ls) - 1          # 0-based start
        r = int(rs)              # 0-based end, exclusive
        k = (r - l).bit_length() - 1
        t = table[k]
        a = t[l]
        b = t[r - (1 << k)]
        if b > a:
            a = b
        out.append(f"{a >> sh} {mask - (a & mask) + 1}")
    sys.stdout.write("\n".join(out) + "\n")


main()
