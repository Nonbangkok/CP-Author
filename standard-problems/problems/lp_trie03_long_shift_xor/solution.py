# Python reference for lp_trie03_long_shift_xor (must pass under the judge's
# x4 time). Same lazy binary trie as solution.cpp; the two children of node v
# live in one flat list at ch[2v] and ch[2v + 1] (0 = none).
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, L = int(data[0]), int(data[1])
    pre = [0] * (n + 1)
    x = 0
    for i in range(n):
        x ^= int(data[2 + i])
        pre[i + 1] = x
    bits = [1 << b for b in range(29, -1, -1)]
    ch = [0] * (2 * (30 * (n + 1) + 1))
    nodes = 1
    ans = 0
    for r in range(L, n + 1):
        y = pre[r - L]
        v = 0
        for bt in bits:
            k = 2 * v + (1 if y & bt else 0)
            w = ch[k]
            if w == 0:
                w = nodes
                nodes += 1
                ch[k] = w
            v = w
        y = pre[r]
        v = 0
        res = 0
        for bt in bits:
            k = 2 * v + (0 if y & bt else 1)  # the opposite bit
            w = ch[k]
            if w:
                res |= bt
                v = w
            else:
                v = ch[k ^ 1]
        if res > ans:
            ans = res
    print(ans)


main()
