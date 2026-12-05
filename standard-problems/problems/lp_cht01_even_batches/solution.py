# Python reference for lp_cht01_even_batches: the same monotone convex hull
# trick as solution.cpp (line j: m = -2 S[j], b = dp[j] + S[j]^2, added once
# i reaches j + L, queried at x = S[i] - T). Python ints never overflow.
import sys


def main():
    data = sys.stdin.buffer.read().split()
    n, L, T, C = int(data[0]), int(data[1]), int(data[2]), int(data[3])
    S = [0] * (n + 1)
    s = 0
    for i in range(1, n + 1):
        s += int(data[3 + i])
        S[i] = s
    dp = [0] * (n + 1)
    hm = []
    hb = []
    head = 0
    for i in range(L, n + 1):
        j = i - L
        if j == 0 or j >= L:
            m = -2 * S[j]
            b = dp[j] + S[j] * S[j]
            add = True
            if len(hm) > head and hm[-1] == m:
                if hb[-1] <= b:
                    add = False
                else:
                    hm.pop()
                    hb.pop()
            if add:
                while len(hm) >= head + 2:
                    m1, b1, m2, b2 = hm[-2], hb[-2], hm[-1], hb[-1]
                    if (b - b1) * (m1 - m2) <= (b2 - b1) * (m1 - m):
                        hm.pop()
                        hb.pop()
                    else:
                        break
                hm.append(m)
                hb.append(b)
        x = S[i] - T
        while len(hm) >= head + 2 and hm[head + 1] * x + hb[head + 1] <= hm[head] * x + hb[head]:
            head += 1
        dp[i] = hm[head] * x + hb[head] + x * x + C
    print(dp[n])


main()
