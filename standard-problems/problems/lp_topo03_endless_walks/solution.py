# Python reference for lp_topo03_endless_walks (must pass under the judge's x4 time).
# Peel dead ends with Kahn's algorithm on the reversed graph; no recursion.
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, m = int(data[0]), int(data[1])
    radj = [[] for _ in range(n + 1)]
    outdeg = [0] * (n + 1)
    for a, b in zip(map(int, data[2:2 + 2 * m:2]), map(int, data[3:3 + 2 * m:2])):
        radj[b].append(a)
        outdeg[a] += 1
    far = [0] * (n + 1)
    peeled = [v for v in range(1, n + 1) if outdeg[v] == 0]
    for v in peeled:  # the list grows while we walk it: a queue without deque
        fv = far[v] + 1
        for u in radj[v]:
            if fv > far[u]:
                far[u] = fv
            outdeg[u] -= 1
            if outdeg[u] == 0:
                peeled.append(u)
    longest = max((far[v] for v in peeled), default=-1)
    print(n - len(peeled), longest)


main()
