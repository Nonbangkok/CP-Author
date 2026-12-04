// Naive for lp_tdp03_through_the_town: for every place x, walk the whole tree
// from x (iterative, explicit stack), remembering through which neighbour of x
// each place was reached; the farthest place in each of those branches gives
// one branch length, and the answer for x is the sum of the two longest.
// (One walk per place is enough; it is O(N^2) either way.) Fine for
// N <= 2,000, times out on the last subtask (its first case has N = 5 * 10^4).
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n;
  cin >> n;
  vector<vector<pair<int, int>>> adj(n + 1);
  for (int i = 0; i < n - 1; i++) {
    int u, v, w;
    cin >> u >> v >> w;
    adj[u].push_back({v, w});
    adj[v].push_back({u, w});
  }
  vector<long long> dist(n + 1), far(n + 1, 0);  // far[y]: farthest place via neighbour y
  vector<int> from(n + 1), branch(n + 1);
  for (int x = 1; x <= n; x++) {
    for (auto [y, w] : adj[x]) far[y] = 0;
    vector<int> st = {x};
    dist[x] = 0;
    from[x] = 0;
    branch[x] = 0;
    while (!st.empty()) {
      int u = st.back();
      st.pop_back();
      if (u != x) far[branch[u]] = max(far[branch[u]], dist[u]);
      for (auto [y, w] : adj[u]) {
        if (y == from[u]) continue;
        from[y] = u;
        dist[y] = dist[u] + w;
        branch[y] = u == x ? y : branch[u];
        st.push_back(y);
      }
    }
    long long best1 = 0, best2 = 0;
    for (auto [y, w] : adj[x]) {
      long long d = far[y];
      if (d > best1) {
        best2 = best1;
        best1 = d;
      } else if (d > best2) {
        best2 = d;
      }
    }
    cout << best1 + best2 << '\n';
  }
}
