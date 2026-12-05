# Python reference for lp_sa02_echo_phrase: suffix array by prefix doubling
# (pairs of ranks packed into one integer key), Kasai's LCP array, then the
# monotone stack over the LCP array as in solution.cpp: a run of c - 1
# adjacent LCP values >= v gives best[c] >= v, followed by suffix maxima.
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
    n, s = int(data[0]), data[1]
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
    best = [0] * (n + 2)
    best[1] = n
    hs, fs = [], []                     # stack of (height, first index of its run)
    for i in range(1, n + 1):
        hi = h[i]
        start = i
        while hs and hs[-1] >= hi:
            height = hs.pop()
            start = fs.pop()
            c = i - start + 1
            if best[c] < height:
                best[c] = height
        hs.append(hi)
        fs.append(start)
    for K in range(n - 1, 0, -1):
        if best[K] < best[K + 1]:
            best[K] = best[K + 1]
    sys.stdout.write(' '.join(map(str, best[1:n + 1])) + '\n')


main()
