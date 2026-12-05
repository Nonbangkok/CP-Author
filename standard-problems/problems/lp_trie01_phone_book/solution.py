# Python reference for lp_trie01_phone_book (must pass under the judge's x4
# time). Same trie as solution.cpp, but the children live in one dict keyed by
# node * 32 + letter instead of a 26-wide array (a list of 26 * 10^6 slots
# would not fit in memory). passc / endc are growing lists.
import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    q = int(data[0])
    nxt = {}
    passc = [0]
    endc = [0]
    out = []
    i = 1
    for _ in range(q):
        op = data[i]
        s = data[i + 1]
        i += 2
        if op == b"+":
            v = 0
            for c in s:
                k = v << 5 | (c - 97)
                w = nxt.get(k)
                if w is None:
                    w = len(passc)
                    nxt[k] = w
                    passc.append(0)
                    endc.append(0)
                v = w
                passc[v] += 1
            endc[v] += 1
        elif op == b"-":
            v = 0
            for c in s:
                v = nxt[v << 5 | (c - 97)]
                passc[v] -= 1
            endc[v] -= 1
        else:
            v = 0
            prefixes = 0
            for c in s:
                v = nxt.get(v << 5 | (c - 97))
                if v is None:
                    break
                prefixes += endc[v]
            starts = 0 if v is None else passc[v]
            out.append(f"{starts} {prefixes}")
    sys.stdout.write("\n".join(out) + "\n")


main()
