// Naive for lp_tdp01_market_day: for every town u, walk the whole tree from u
// (iterative, with an explicit stack) adding c_x * dist(u, x). O(N^2): fine for
// N <= 2,000, times out on the last subtask (its first case is a 5 * 10^4 path).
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
  vector<long long> dist(n + 1);
  vector<int> from(n + 1);
  for (int u = 1; u <= n; u++) {
    long long sum = 0;
    vector<int> st = {u};
    dist[u] = 0;
    from[u] = 0;
    while (!st.empty()) {
      int x = st.back();
      st.pop_back();
      sum += c[x] * dist[x];
      for (auto [y, w] : adj[x]) {
        if (y == from[x]) continue;
        from[y] = x;
        dist[y] = dist[x] + w;
        st.push_back(y);
      }
    }
    cout << sum << '\n';
  }
}
