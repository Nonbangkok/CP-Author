# Python reference for lp_ddp02_gentle_numbers (must pass under the judge's x4 time).
# Forward digit DP over N's digits, F(N) = gentle multiples of M in [1, N]:
#   free[last][rem] = started prefixes already below N's prefix (non-tight),
#   plus the single tight prefix (N's own digits) while it is still gentle.
# At each position: every free prefix takes any digit within D of its last;
# a number shorter than N starts here with digit 1..9 (the zeros before it are
# padding, so its first digit is free); the tight prefix branches into the
# digits below N[i]. Since the new remainder depends only on the new digit d,
# the rows of all lasts within D of d are summed first (zip + sum), then moved.
import sys

MOD = 1_000_000_007


def main() -> None:
    data = sys.stdin.read().split()
    lo, hi, D, M = data[0], data[1], int(data[2]), int(data[3])
    target = [[(r * 10 + d) % M for r in range(M)] for d in range(10)]

    def F(num: str) -> int:
        if num == "0":
            return 0
        free = [[0] * M for _ in range(10)]
        tight_ok, tight_last, tight_rem = True, -1, 0
        for i, ch in enumerate(num):
            c = int(ch)
            new = [[0] * M for _ in range(10)]
            for d in range(10):
                rows = free[max(0, d - D):min(9, d + D) + 1]
                moved = new[d]
                to = target[d]
                for r, v in enumerate(map(sum, zip(*rows))):
                    if v:
                        moved[to[r]] += v
            if i > 0:
                for d in range(1, 10):
                    new[d][d % M] += 1
            if tight_ok:
                for d in range(1 if i == 0 else 0, c):
                    if i == 0 or abs(d - tight_last) <= D:
                        new[d][(tight_rem * 10 + d) % M] += 1
                if i > 0 and abs(c - tight_last) > D:
                    tight_ok = False
                tight_last, tight_rem = c, (tight_rem * 10 + c) % M
            free = [[v % MOD for v in row] for row in new]
        total = sum(row[0] for row in free)
        if tight_ok and tight_rem == 0:
            total += 1
        return total % MOD

    def minus_one(s: str) -> str:
        return str(int(s) - 1)

    print((F(hi) - F(minus_one(lo))) % MOD)


main()
