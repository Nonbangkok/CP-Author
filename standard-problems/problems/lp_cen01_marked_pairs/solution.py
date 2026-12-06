# Python reference for lp_cen01_marked_pairs (must pass under the judge's x4
# time). It does NOT use centroid decomposition: it counts with long-path
# decomposition, O(N) per run, which also makes it an independent check of
# solution.cpp. Same complement as the C++:
#   answer = pairs at distance K in the tree - pairs at distance K in the
#            forest left after deleting the marked posts.
# In each rooted piece, a post's "long child" is the child with the tallest
# subtree. Positions are handed out by an explicit-stack DFS that pops the
# long child right after its parent, so every long path is a block of
# consecutive positions, and cnt[pos[v] + d] can hold the number of posts d
# steps below v: v inherits its long child's block for free (shifted by one)
# and only the other children are merged in by hand, each after its pairs
# with everything already in v's block are counted. Every post is merged by
# hand at most once per long path it heads, so a run is O(N).
import sys


def count(n, k, adj, alive):
    pos = [0] * (n + 1)
    par = [0] * (n + 1)
    height = [0] * (n + 1)
    longc = [0] * (n + 1)
    seen = [False] * (n + 1)
    cnt = [0] * (n + 1)
    total = 0
    cur = 0
    for r in range(1, n + 1):
        if not alive[r] or seen[r]:
            continue
        # order with parents first, then heights from the back
        order = [r]
        seen[r] = True
        par[r] = 0
        i = 0
        while i < len(order):
            u = order[i]
            i += 1
            for v in adj[u]:
                if alive[v] and not seen[v]:
                    seen[v] = True
                    par[v] = u
                    order.append(v)
        for u in reversed(order):
            h = height[u] + 1
            height[u] = h
            p = par[u]
            if p and h > height[p]:
                height[p] = h
                longc[p] = u
        # positions: the long child is pushed last so it is popped next
        st = [r]
        while st:
            u = st.pop()
            pos[u] = cur
            cur += 1
            lc = longc[u]
            pu = par[u]
            for v in adj[u]:
                if v != pu and v != lc and alive[v]:
                    st.append(v)
            if lc:
                st.append(lc)
        # children before parents
        for u in reversed(order):
            base = pos[u]
            cnt[base] = 1
            hu = height[u]
            if k < hu:
                total += cnt[base + k]      # u with the posts K below it on its long path
            lc = longc[u]
            pu = par[u]
            for c in adj[u]:
                if c == pu or c == lc or not alive[c]:
                    continue
                cb = pos[c]
                hc = height[c]
                # pairs: d below c is d + 1 below u, partner needs k - d - 1 below u
                lo = k - hc
                if lo < 0:
                    lo = 0
                for need in range(lo, k):
                    if need >= hu:
                        break
                    total += cnt[cb + k - 1 - need] * cnt[base + need]
                for d in range(hc):
                    cnt[base + d + 1] += cnt[cb + d]
    return total


def main():
    data = sys.stdin.buffer.read().split()
    n, k = int(data[0]), int(data[1])
    mark = data[2].decode()
    adj = [[] for _ in range(n + 1)]
    for i in range(2, n + 1):
        p = int(data[1 + i])
        adj[i].append(p)
        adj[p].append(i)
    everyone = [True] * (n + 1)
    unmarked = [True] + [c == "0" for c in mark]
    print(count(n, k, adj, everyone) - count(n, k, adj, unmarked))


main()
