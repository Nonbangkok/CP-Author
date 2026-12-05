# Python reference for lp_sa01_banner_pieces: suffix array by prefix doubling
# (each round sorts the start positions by the pair (rank of the first k
# letters, rank of the next k) packed into one integer), Kasai's LCP array,
# then the same per-suffix count as solution.cpp:
#   X += |[max(h[i] + 1, A), min(len_i, B)]|,  Y += |[max(h[i] + 1, A), min(h[i+1], B)]|.
import sys


def suffix_array(s):
    n = len(s)
    rk = [ord(c) for c in s]
    sa = sorted(range(n), key=rk.__getitem__)
    shift = max(n, 128) + 1                 # ranks (and letters) stay below it
    k = 1
    while True:
        key = [rk[i] * shift + (rk[i + k] + 1 if i + k < n else 0) for i in range(n)]
        sa.sort(key=key.__getitem__)
        new = [0] * n
        r = 0
        prev = key[sa[0]]
        for i in sa:
            ki = key[i]
            if ki != prev:
                r += 1
                prev = ki
            new[i] = r
        rk = new
        if r == n - 1:
            return sa, rk
        k <<= 1


def main():
    data = sys.stdin.read().split()
    n, A, B, s = int(data[0]), int(data[1]), int(data[2]), data[3]
    if n == 1:
        sa, rk = [0], [0]
    else:
        sa, rk = suffix_array(s)
    h = [0] * (n + 1)
    k = 0
    for i in range(n):
        r = rk[i]
        if r == 0:
            k = 0
            continue
        j = sa[r - 1]
        while i + k < n and j + k < n and s[i + k] == s[j + k]:
            k += 1
        h[r] = k
        if k:
            k -= 1
    X = Y = 0
    for i in range(n):
        lo = max(h[i] + 1, A)
        hi = min(n - sa[i], B)
        if hi >= lo:
            X += hi - lo + 1
        hi = min(h[i + 1], B)
        if hi >= lo:
            Y += hi - lo + 1
    print(X)
    print(Y)


main()
