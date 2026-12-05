// Reference for lp_tdp03_through_the_town: top-2 downward branches plus an
// upward value, in two passes over an iterative DFS order (no recursion: the
// bamboo case is about 5 * 10^4 deep).
// Pass 1, children before parents: d1[v] >= d2[v] are the two longest
// branches that go down from v through different children (0 when missing),
// and from1[v] is the child that gives d1[v].
// Pass 2, parents before children: up[v] = the longest walk from v whose first
// step goes to its parent p = w(p, v) + max(up[p], best branch of p that does
// not go down through v), i.e. d2[p] when from1[p] == v and d1[p] otherwise.
// A route through v leaves v along at most two different branches, so the
// answer is the sum of the two largest of d1[v], d2[v], up[v]: d1 + max(d2, up).
// O(N); lengths reach 5 * 10^10, so long long.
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

  vector<long long> d1(n + 1, 0), d2(n + 1, 0);
  vector<int> from1(n + 1, 0);
  for (int i = n - 1; i >= 1; i--) {
    int v = order[i], p = parent[v];
    long long len = d1[v] + pw[v];
    if (len > d1[p]) {
      d2[p] = d1[p];
      d1[p] = len;
      from1[p] = v;
    } else if (len > d2[p]) {
      d2[p] = len;
    }
  }
  vector<long long> up(n + 1, 0);
  for (int i = 1; i < n; i++) {
    int v = order[i], p = parent[v];
    long long other = from1[p] == v ? d2[p] : d1[p];
    up[v] = pw[v] + max(up[p], other);
  }

  string out;
  out.reserve((size_t)n * 13);
  for (int v = 1; v <= n; v++) {
    out += to_string(d1[v] + max(d2[v], up[v]));
    out += '\n';
  }
  cout << out;
}
