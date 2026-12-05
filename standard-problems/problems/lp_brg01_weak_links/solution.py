# Python reference for lp_brg01_weak_links (must pass under the judge's x4 time).
# Independent route from solution.cpp. One iterative DFS only records the tree
# (preorder, parent, parent cable); everything else is array passes:
#   weak links: every non-tree cable joins a server to one of its ancestors
#   (in an undirected DFS there are no cross cables). Add +1 at the lower end
#   and -1 at the upper end; summed over a subtree, the total is the number of
#   non-tree cables that leave the subtree upwards. The tree cable above v is a
#   weak link exactly when that total is 0. A second cable parallel to a tree
#   cable is a non-tree cable, so it saves it.
#   critical servers: low[v] from the same non-tree cables, pushed up the tree
#   in reverse preorder, with the usual rules (root: two or more children).
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, m = int(data[0]), int(data[1])
    ea = list(map(int, data[2:2 + 2 * m:2]))
    eb = list(map(int, data[3:3 + 2 * m:2]))
    adj = [[] for _ in range(n + 1)]
    for i in range(m):
        adj[ea[i]].append(i)
        adj[eb[i]].append(i)

    tin = [0] * (n + 1)
    par = [0] * (n + 1)
    pe = [-1] * (n + 1)
    it = [0] * (n + 1)
    tree = [False] * m
    order = []
    timer = 0
    for s in range(1, n + 1):
        if tin[s]:
            continue
        timer += 1
        tin[s] = timer
        order.append(s)
        st = [s]
        while st:
            u = st[-1]
            lst = adj[u]
            i = it[u]
            while i < len(lst):
                e = lst[i]
                i += 1
                v = ea[e] ^ eb[e] ^ u
                if not tin[v]:
                    break
            else:
                it[u] = i
                st.pop()
                continue
            it[u] = i
            timer += 1
            tin[v] = timer
            par[v] = u
            pe[v] = e
            tree[e] = True
            order.append(v)
            st.append(v)

    up = [0] * (n + 1)
    low = tin[:]
    for e in range(m):
        if tree[e]:
            continue
        a, b = ea[e], eb[e]
        if tin[a] < tin[b]:
            a, b = b, a                     # a is the lower end, b its ancestor
        up[a] += 1
        up[b] -= 1
        if tin[b] < low[a]:
            low[a] = tin[b]

    weak = ['0'] * m
    critical = [False] * (n + 1)
    kids = [0] * (n + 1)
    for v in reversed(order):
        e = pe[v]
        if e < 0:
            if kids[v] >= 2:
                critical[v] = True
            continue
        p = par[v]
        if up[v] == 0:
            weak[e] = '1'
        up[p] += up[v]
        if low[v] < low[p]:
            low[p] = low[v]
        if pe[p] < 0:
            kids[p] += 1
        elif low[v] >= tin[p]:
            critical[p] = True

    sys.stdout.write(''.join(weak) + '\n' + str(sum(critical)) + '\n')


main()
