# Python reference for lp_game01_last_stick_loses (must pass under the judge's x4 time).
# Independent route from solution.cpp: forward marking. Walking the pile sizes
# upwards, a size is a WIN when nobody can move from it (misere) or when some
# earlier LOSE size marked it; every LOSE size m marks m + s for each amount s.
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    k, q = int(data[0]), int(data[1])
    amounts = sorted(int(x) for x in data[2:2 + k])
    queries = [int(x) for x in data[2 + k:2 + k + q]]
    top = max(queries)
    smallest = amounts[0]
    marked = bytearray(top + 1)
    win = bytearray(top + 1)
    for m in range(top + 1):
        if m < smallest or marked[m]:
            win[m] = 1
        else:
            for a in amounts:
                t = m + a
                if t > top:
                    break
                marked[t] = 1
    sys.stdout.write("".join("First\n" if win[x] else "Second\n" for x in queries))


main()
