# Python reference for lp_game03_divisor_duel (must pass under the judge's x4 time).
# Independent route from solution.cpp: forward pushing. Once g[t] is known, every
# pile t + d with d | t and d >= 2 can move to t (d is then a divisor of t + d
# with 1 < d < t + d), so bit g[t] is ORed into reach[t + d]; g[s] is the lowest
# zero bit of reach[s].
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    t = int(data[0])
    pos = 1
    tests = []
    top = 1
    for _ in range(t):
        n = int(data[pos])
        piles = [int(v) for v in data[pos + 1:pos + 1 + n]]
        pos += 1 + n
        tests.append(piles)
        top = max(top, max(piles))
    divs = [[] for _ in range(top + 1)]          # divisors d >= 2 of t with t + d <= top
    for d in range(2, top // 2 + 1):
        for m in range(d, top - d + 1, d):
            divs[m].append(d)
    reach = [0] * (top + 1)
    g = [0] * (top + 1)
    for s in range(1, top + 1):
        r = reach[s]
        v = (~r & (r + 1)).bit_length() - 1
        g[s] = v
        bit = 1 << v
        for d in divs[s]:
            reach[s + d] |= bit
    out = []
    for piles in tests:
        x = 0
        for s in piles:
            x ^= g[s]
        out.append("First" if x else "Second")
    sys.stdout.write("\n".join(out) + "\n")


main()
