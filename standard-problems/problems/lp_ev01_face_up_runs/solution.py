# Python reference for lp_ev01_face_up_runs (must pass under the judge's x4 time).
# Independent route from solution.cpp: count by cards and pairs instead of by
# group starts. Around the circle, groups = (face-up cards) - (adjacent pairs
# that are both up), except when every card is up (N - N = 0, but 1 group).
# So E = sum u_i - sum u_i * u_{i+1} + prod u_i.
import sys

MOD = 1_000_000_007


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    up = [int(data[1 + 2 * i]) * pow(int(data[2 + 2 * i]), MOD - 2, MOD) % MOD for i in range(n)]
    cards = sum(up) % MOD
    pairs = 0
    everything = 1
    for i in range(n):
        pairs += up[i] * up[i - 1] % MOD
        everything = everything * up[i] % MOD
    print((cards - pairs + everything) % MOD)


main()
