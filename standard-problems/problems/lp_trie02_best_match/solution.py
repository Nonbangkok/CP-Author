# Python reference for lp_trie02_best_match (must pass under the judge's x4
# time). Same trie as solution.cpp; the children live in one dict keyed by
# node * 32 + letter, passc is a growing list with passc[0] = N.
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    n, q = int(data[0]), int(data[1])
    nxt = {}
    passc = [n]
    for s in data[2:2 + n]:
        v = 0
        for c in s:
            k = v << 5 | (c - 97)
            w = nxt.get(k)
            if w is None:
                w = len(passc)
                nxt[k] = w
                passc.append(0)
            v = w
            passc[v] += 1
    out = []
    get = nxt.get
    for t in data[2 + n:2 + n + q]:
        v = 0
        depth = 0
        for c in t:
            w = get(v << 5 | (c - 97))
            if w is None:
                break
            v = w
            depth += 1
        out.append(f"{depth} {passc[v]}")
    sys.stdout.write("\n".join(out) + "\n")


main()
