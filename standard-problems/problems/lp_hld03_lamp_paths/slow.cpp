// Naive for lp_hld03_lamp_paths: root the wires at lamp 1 once (parent, depth
// and child lists from an explicit-stack DFS) and keep every lamp's state in
// an array. A path operation climbs from the deeper end one wire at a time
// until both ends meet, flipping or counting each lamp on the way; a subtree
// flip walks the whole subtree with a stack. O(path length) or O(subtree size)
// per operation: fine for N, Q <= 5,000, times out on a long line of lamps
// when the operations join far-apart lamps.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, q;
  cin >> n >> q;
  vector<vector<int>> adj(n + 1), kids(n + 1);
  for (int i = 2; i <= n; i++) {
    int p;
    cin >> p;
    adj[i].push_back(p);
    adj[p].push_back(i);
  }
  vector<int> par(n + 1, 0), dep(n + 1, 0), st = {1};
  while (!st.empty()) {
    int u = st.back();
    st.pop_back();
    for (int v : adj[u])
      if (v != par[u]) {
        par[v] = u;
        dep[v] = dep[u] + 1;
        kids[u].push_back(v);
        st.push_back(v);
      }
  }
  vector<char> on(n + 1, 0);
  while (q--) {
    int type, u, v = 0;
    cin >> type >> u;
    if (type != 2) cin >> v;
    if (type == 2) {
      st.assign(1, u);
      while (!st.empty()) {
        int y = st.back();
        st.pop_back();
        on[y] ^= 1;
        for (int c : kids[y]) st.push_back(c);
      }
      continue;
    }
    int lit = 0;
    while (u != v) {
      if (dep[u] < dep[v]) swap(u, v);
      if (type == 1) on[u] ^= 1;
      else lit += on[u];
      u = par[u];
    }
    if (type == 1) on[u] ^= 1;
    else cout << lit + on[u] << '\n';
  }
}
