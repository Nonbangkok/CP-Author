// Reference for lp_trie01_phone_book (Phone Book): array-based trie over
// a-z. Every node keeps pass[v] (stored names whose path goes through v, so
// names that start with v's string) and endc[v] (stored names that end
// exactly at v). "+ s" adds 1 along the path, "- s" subtracts 1 (nodes are
// never freed; a node whose count drops to 0 just answers 0). "? p" walks p:
// the second number sums endc[] on the way (names that are prefixes of p,
// root excluded since names are non-empty), the first is pass[] at the end of
// p, or 0 if p falls off the trie. Nodes <= total length + 1. O(total length).
#include <bits/stdc++.h>
using namespace std;

const int MAXNODES = 1000000 + 1;  // root + at most one new node per letter
int nxt[MAXNODES][26];             // 0 = no child (the root is never a child)
int passc[MAXNODES], endc[MAXNODES];
int nodes = 1;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int q;
  cin >> q;
  string op, s, out;
  for (int i = 0; i < q; i++) {
    cin >> op >> s;
    if (op == "+") {
      int v = 0;
      for (char ch : s) {
        int c = ch - 'a';
        if (nxt[v][c] == 0) nxt[v][c] = nodes++;
        v = nxt[v][c];
        passc[v]++;
      }
      endc[v]++;
    } else if (op == "-") {
      int v = 0;
      for (char ch : s) {
        v = nxt[v][ch - 'a'];  // the name is stored, so the path exists
        passc[v]--;
      }
      endc[v]--;
    } else {
      int v = 0, prefixes = 0;
      bool fell = false;
      for (char ch : s) {
        int c = ch - 'a';
        if (nxt[v][c] == 0) {
          fell = true;
          break;
        }
        v = nxt[v][c];
        prefixes += endc[v];
      }
      int starts = fell ? 0 : passc[v];
      out += to_string(starts) + ' ' + to_string(prefixes) + '\n';
    }
  }
  cout << out;
}
