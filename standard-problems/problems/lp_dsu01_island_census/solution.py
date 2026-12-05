# Python reference for lp_dsu01_island_census (must pass under the judge's x4 time).
# Same DSU as solution.cpp: size and population kept at the root, union by
# size, find by path halving in a loop (no recursion).
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, q = int(data[0]), int(data[1])
    parent = list(range(n + 1))
    size = [1] * (n + 1)
    pop = [0] + [int(x) for x in data[2:2 + n]]
    groups = n
    out = []
    pos = 2 + n
    for _ in range(q):
        t = data[pos]
        if t == b"1":
            a, b = int(data[pos + 1]), int(data[pos + 2])
            pos += 3
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            while parent[b] != b:
                parent[b] = parent[parent[b]]
                b = parent[b]
            if a == b:
                continue
            if size[a] < size[b]:
                a, b = b, a
            parent[b] = a
            size[a] += size[b]
            pop[a] += pop[b]
            groups -= 1
        elif t == b"2":
            a = int(data[pos + 1])
            pos += 2
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            out.append(f"{size[a]} {pop[a]}")
        else:
            pos += 1
            out.append(str(groups))
    sys.stdout.write("\n".join(out) + "\n")


main()
