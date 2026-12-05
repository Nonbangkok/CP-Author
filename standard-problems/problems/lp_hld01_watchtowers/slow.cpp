// Naive for lp_hld01_watchtowers: root the trails at tower 1 once (parent and
// depth from an explicit-stack DFS), keep the heights in an array, and answer
// "2 u v" by climbing from the deeper end one trail at a time until both ends
// meet, keeping the tallest height seen and how many towers have it.
// O(path length) per question: fine for N, Q <= 5,000, times out on a long
// line of towers when the questions join far-apart towers.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, q;
  cin >> n >> q;
  vector<int> h(n + 1);
  for (int i = 1; i <= n; i++) cin >> h[i];
  vector<vector<int>> adj(n + 1);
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
        st.push_back(v);
      }
  }
  while (q--) {
    int type, u, v;
    cin >> type >> u >> v;
    if (type == 1) {
      h[u] = v;
      continue;
    }
    int best = 0, cnt = 0;
    auto see = [&](int x) {
      if (h[x] > best) best = h[x], cnt = 1;
      else if (h[x] == best) cnt++;
    };
    while (u != v) {
      if (dep[u] < dep[v]) swap(u, v);
      see(u);
      u = par[u];
    }
    see(u);
    cout << best << ' ' << cnt << '\n';
  }
}
