// Reference for lp_trie03_long_shift_xor (Long Shift XOR): with prefix XORs
// pre[0] = 0, pre[r] = a_1 ^ ... ^ a_r, the shift l..r has key pre[r] ^ pre[l-1]
// and is long enough exactly when l - 1 <= r - L. So walk r = L..N, insert
// pre[r - L] into a binary trie (bits 29 down to 0) just before asking for
// the best partner of pre[r]: at every bit, go to the child with the opposite
// bit when it exists. The trie then holds exactly pre[0..r-L]. Nodes <=
// 30 * (N + 1) + 1. O(30 N), no recursion.
#include <bits/stdc++.h>
using namespace std;

const int B = 30;
const int MAXN = 200000;
const int MAXNODES = B * (MAXN + 1) + 1;
int nxt[MAXNODES][2];  // 0 = no child
int nodes = 1;

void insert(int x) {
  int v = 0;
  for (int b = B - 1; b >= 0; b--) {
    int bit = (x >> b) & 1;
    if (nxt[v][bit] == 0) nxt[v][bit] = nodes++;
    v = nxt[v][bit];
  }
}

int best_with(int x) {  // max x ^ y over the y stored so far (trie not empty)
  int v = 0, res = 0;
  for (int b = B - 1; b >= 0; b--) {
    int want = ((x >> b) & 1) ^ 1;
    if (nxt[v][want]) {
      res |= 1 << b;
      v = nxt[v][want];
    } else {
      v = nxt[v][want ^ 1];
    }
  }
  return res;
}

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, L;
  cin >> n >> L;
  vector<int> pre(n + 1, 0);
  for (int i = 1; i <= n; i++) {
    int a;
    cin >> a;
    pre[i] = pre[i - 1] ^ a;
  }
  int ans = 0;
  for (int r = L; r <= n; r++) {
    insert(pre[r - L]);
    ans = max(ans, best_with(pre[r]));
  }
  cout << ans << '\n';
}
