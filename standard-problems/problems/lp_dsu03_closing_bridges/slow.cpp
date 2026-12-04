// Naive: after every closure, rebuild a fresh DSU over all bridges still open
// and count the parts. O(N + M) per closure, O(Q (N + M)) in all: fine for
// N, M <= 3,000, times out on the last subtask.
#include <bits/stdc++.h>
using namespace std;

vector<int> parent;

int find(int x) {
  while (parent[x] != x) {
    parent[x] = parent[parent[x]];
    x = parent[x];
  }
  return x;
}

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, m;
  cin >> n >> m;
  vector<int> eu(m + 1), ev(m + 1);
  for (int i = 1; i <= m; i++) cin >> eu[i] >> ev[i];
  int q;
  cin >> q;
  vector<char> closed(m + 1, 0);
  parent.resize(n + 1);
  while (q--) {
    int e;
    cin >> e;
    closed[e] = 1;
    iota(parent.begin(), parent.end(), 0);
    int parts = n;
    for (int i = 1; i <= m; i++) {
      if (closed[i]) continue;
      int a = find(eu[i]), b = find(ev[i]);
      if (a != b) {
        parent[a] = b;
        parts--;
      }
    }
    cout << parts << '\n';
  }
}
