# Python reference for lp_topo01_course_order (must pass under the judge's x4 time).
# Kahn's algorithm with heapq as the min-heap; no recursion. Whatever comes out
# of the heap is printed; line 2 is empty when nothing can be made.
import heapq
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, m = int(data[0]), int(data[1])
    adj = [[] for _ in range(n + 1)]
    indeg = [0] * (n + 1)
    src = data[2:2 + 2 * m:2]
    dst = data[3:3 + 2 * m:2]
    for a, b in zip(map(int, src), map(int, dst)):
        adj[a].append(b)
        indeg[b] += 1
    ready = [v for v in range(1, n + 1) if indeg[v] == 0]
    heapq.heapify(ready)
    order = []
    pop, push = heapq.heappop, heapq.heappush
    while ready:
        u = pop(ready)
        order.append(u)
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                push(ready, v)
    sys.stdout.write(f"{len(order)}\n{' '.join(map(str, order))}\n")


main()
