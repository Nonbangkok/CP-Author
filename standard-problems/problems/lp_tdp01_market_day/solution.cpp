// Reference for lp_tdp01_market_day: rerooting in two passes over an
// iterative DFS order (no recursion: the bamboo case is 5 * 10^4 deep).
// Pass 1, children before parents: cnt[v] = stalls in v's subtree and
// down[v] = sum of c_x * dist(v, x) over the subtree of v.
// Pass 2, parents before children: moving the market from p to its child v
// over a road of length w brings the cnt[v] stalls of v's subtree w closer and
// the other C - cnt[v] stalls w farther, so ans[v] = ans[p] + w * (C - 2 cnt[v]).
// O(N); answers reach about 2.5 * 10^17, so everything is long long.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n;
  cin >> n;
  vector<long long> c(n + 1);
  for (int i = 1; i <= n; i++) cin >> c[i];
  vector<vector<pair<int, int>>> adj(n + 1);
  for (int i = 0; i < n - 1; i++) {
    int u, v, w;
    cin >> u >> v >> w;
    adj[u].push_back({v, w});
    adj[v].push_back({u, w});
  }

  vector<int> parent(n + 1, 0), order;
  vector<long long> pw(n + 1, 0);  // length of the road from v up to its parent
  order.reserve(n);
  vector<int> st = {1};
  while (!st.empty()) {
    int u = st.back();
    st.pop_back();
    order.push_back(u);
    for (auto [v, w] : adj[u]) {
      if (v == parent[u]) continue;
      parent[v] = u;
      pw[v] = w;
      st.push_back(v);
    }
  }

  vector<long long> cnt(c), down(n + 1, 0);
  for (int i = n - 1; i >= 1; i--) {
    int v = order[i], p = parent[v];
    cnt[p] += cnt[v];
    down[p] += down[v] + cnt[v] * pw[v];
  }
  long long total = cnt[1];
  vector<long long> ans(n + 1, 0);
  ans[1] = down[1];
  for (int i = 1; i < n; i++) {
    int v = order[i], p = parent[v];
    ans[v] = ans[p] + pw[v] * (total - 2 * cnt[v]);
  }

  string out;
  out.reserve((size_t)n * 20);
  for (int v = 1; v <= n; v++) {
    out += to_string(ans[v]);
    out += '\n';
  }
  cout << out;
}
