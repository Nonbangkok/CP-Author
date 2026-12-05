# Python reference for lp_cht02_taxi_fares: the same Li Chao tree over the
# distances 1..D with segment insertion and a rollback log as solution.cpp.
# Node lines live in two flat lists TA (a) and TB (b); an empty node has
# TA = INF. Every change is logged as (node, old a, old b); a cancel pops the
# log back to the size it had before the newest active company was added.
# The range split uses an explicit stack, the descent and the ask are loops.
import sys
def main():
    data = sys.stdin.buffer.read().split()
    q = int(data[0]); D = 10**6; INF = 1 << 62
    TA = [INF] * (4 * D); TB = [0] * (4 * D)
    lv = []; la = []; lb = []; mark = []; out = []
    pos = 1
    for _ in range(q):
        t = data[pos]; pos += 1
        if t == b'1':
            a = int(data[pos]); b = int(data[pos+1]); lo = int(data[pos+2]); hi = int(data[pos+3]); pos += 4
            mark.append(len(lv))
            st = [(1, 1, D)]
            while st:
                v, l, r = st.pop()
                if hi < l or r < lo: continue
                if lo <= l and r <= hi:
                    na, nb = a, b
                    while True:
                        ca = TA[v]; cb = TB[v]
                        if ca == INF:
                            lv.append(v); la.append(ca); lb.append(cb); TA[v] = na; TB[v] = nb; break
                        wl = na + nb * l < ca + cb * l; wr = na + nb * r < ca + cb * r
                        if not wl and not wr: break
                        if wl and wr:
                            lv.append(v); la.append(ca); lb.append(cb); TA[v] = na; TB[v] = nb; break
                        m = (l + r) >> 1
                        if na + nb * m < ca + cb * m:
                            lv.append(v); la.append(ca); lb.append(cb); TA[v] = na; TB[v] = nb
                            na, nb, ca, cb = ca, cb, na, nb
                        if na + nb * l < ca + cb * l: v = 2 * v; r = m
                        else: v = 2 * v + 1; l = m + 1
                    continue
                m = (l + r) >> 1
                st.append((2 * v, l, m)); st.append((2 * v + 1, m + 1, r))
        elif t == b'2':
            d = int(data[pos]); pos += 1
            v = 1; l = 1; r = D; best = INF
            while True:
                ca = TA[v]
                if ca != INF:
                    x = ca + TB[v] * d
                    if x < best: best = x
                if l == r: break
                m = (l + r) >> 1
                if d <= m: v = 2 * v; r = m
                else: v = 2 * v + 1; l = m + 1
            out.append(best if best != INF else -1)
        else:
            k = mark.pop()
            while len(lv) > k:
                v = lv.pop(); TA[v] = la.pop(); TB[v] = lb.pop()
    sys.stdout.write("\n".join(map(str, out)) + "\n")
main()
