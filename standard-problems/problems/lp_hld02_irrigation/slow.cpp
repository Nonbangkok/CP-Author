// Naive for lp_hld02_irrigation: root the canals at field 1 once (parent,
// depth and child lists from an explicit-stack DFS) and keep the water of
// every field in an array.
//   - "1 u v x d": climb from both ends to the meeting point, collecting the
//     fields from u up and from v up, then hand out x, x + d, ... in the order
//     u ... meeting point ... v.
//   - "2 u x": walk the whole zone of u with a stack.
//   - "3 u v": climb from the deeper end one canal at a time, adding the water.
// O(path length) or O(zone size) per operation: fine for N, Q <= 5,000,
// times out on a long line of fields when the operations join far-apart fields.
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
  vector<long long> w(n + 1, 0);
  vector<int> left, right;
  while (q--) {
    int type;
    cin >> type;
    if (type == 1) {
      int u, v;
      long long x, d;
      cin >> u >> v >> x >> d;
      left.clear();
      right.clear();
      while (u != v) {
        if (dep[u] >= dep[v]) {
          left.push_back(u);
          u = par[u];
        } else {
          right.push_back(v);
          v = par[v];
        }
      }
      left.push_back(u);  // the meeting point
      left.insert(left.end(), right.rbegin(), right.rend());
      for (size_t t = 0; t < left.size(); t++) w[left[t]] += x + (long long)t * d;
    } else if (type == 2) {
      int u;
      long long x;
      cin >> u >> x;
      st.assign(1, u);
      while (!st.empty()) {
        int y = st.back();
        st.pop_back();
        w[y] += x;
        for (int c : kids[y]) st.push_back(c);
      }
    } else {
      int u, v;
      cin >> u >> v;
      long long s = 0;
      while (u != v) {
        if (dep[u] < dep[v]) swap(u, v);
        s += w[u];
        u = par[u];
      }
      s += w[u];
      cout << s << '\n';
    }
  }
}
