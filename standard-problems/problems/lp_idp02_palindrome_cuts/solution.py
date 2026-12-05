# Python reference for lp_idp02_palindrome_cuts (must pass under the judge's x4 time).
# Grows every palindrome from its centre instead of building the N^2 table.
# Centres are taken left to right (letter c, then the gap after it), so when
# palindrome s[l..r] is found, best[l] is already final: every palindrome
# ending at l - 1 has its centre before l. Work = number of palindromic
# substrings, at most N(N+1)/2 = 4.5 * 10^6 (all one letter).
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    s = data[1]
    INF = n + 1
    best = [INF] * (n + 1)
    best[0] = 0
    for c in range(n):
        for l, r in ((c, c), (c, c + 1)):
            while l >= 0 and r < n and s[l] == s[r]:
                v = best[l] + 1
                if v < best[r + 1]:
                    best[r + 1] = v
                l -= 1
                r += 1
    print(best[n])


main()
