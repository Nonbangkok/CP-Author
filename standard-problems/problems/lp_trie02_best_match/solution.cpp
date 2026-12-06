// Reference for lp_trie02_best_match (Best Match): put the N stored words in
// an array-based trie where passc[v] = how many stored words go through node
// v (passc[root] = N). For a query, walk down while the next letter has a
// child. The depth reached is the longest prefix the query shares with some
// stored word, and passc[] at that node counts every stored word sharing that
// prefix (for depth 0 that is all N words). Nodes <= total length of the
// stored words + 1. O(total length).
#include <bits/stdc++.h>
using namespace std;

const int MAXNODES = 1000000 + 1;
int nxt[MAXNODES][26];  // 0 = no child
int passc[MAXNODES];
int nodes = 1;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, q;
  cin >> n >> q;
  string s;
  for (int i = 0; i < n; i++) {
    cin >> s;
    int v = 0;
    passc[0]++;
    for (char ch : s) {
      int c = ch - 'a';
      if (nxt[v][c] == 0) nxt[v][c] = nodes++;
      v = nxt[v][c];
      passc[v]++;
    }
  }
  string out;
  for (int j = 0; j < q; j++) {
    cin >> s;
    int v = 0, depth = 0;
    for (char ch : s) {
      int c = ch - 'a';
      if (nxt[v][c] == 0) break;
      v = nxt[v][c];
      depth++;
    }
    out += to_string(depth) + ' ' + to_string(passc[v]) + '\n';
  }
  cout << out;
}
