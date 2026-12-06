// Reference for lp_scc01_one_way_districts: Kosaraju with both passes
// iterative (no recursion, the graph can be one 200,000-long cycle).
// Pass 1 records the finish order on the roads, pass 2 walks the reversed
// roads in reverse finish order; every walk of pass 2 is one district.
// A district is a dead end when no road leaves it for another district.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, m;
  cin >> n >> m;
  vector<int> ea(m), eb(m);
  vector<vector<int>> g(n + 1), rg(n + 1);
  for (int i = 0; i < m; i++) {
    cin >> ea[i] >> eb[i];
    g[ea[i]].push_back(eb[i]);
    rg[eb[i]].push_back(ea[i]);
  }

  vector<int> nxt(n + 1, 0), order, st;
  vector<char> vis(n + 1, 0);
  order.reserve(n);
  for (int s = 1; s <= n; s++) {
    if (vis[s]) continue;
    vis[s] = 1;
    st.push_back(s);
    while (!st.empty()) {
      int u = st.back();
      if (nxt[u] < (int)g[u].size()) {
        int v = g[u][nxt[u]++];
        if (!vis[v]) {
          vis[v] = 1;
          st.push_back(v);
        }
      } else {
        order.push_back(u);
        st.pop_back();
      }
    }
  }

  vector<int> comp(n + 1, -1);
  int c = 0;
  for (int i = n - 1; i >= 0; i--) {
    int s = order[i];
    if (comp[s] != -1) continue;
    comp[s] = c;
    st.push_back(s);
    while (!st.empty()) {
      int u = st.back();
      st.pop_back();
      for (int v : rg[u])
        if (comp[v] == -1) {
          comp[v] = c;
          st.push_back(v);
        }
    }
    c++;
  }

  vector<int> sz(c, 0);
  vector<char> leaves(c, 0);
  for (int v = 1; v <= n; v++) sz[comp[v]]++;
  for (int i = 0; i < m; i++)
    if (comp[ea[i]] != comp[eb[i]]) leaves[comp[ea[i]]] = 1;
  int largest = *max_element(sz.begin(), sz.end());
  int deadEnds = 0;
  for (int k = 0; k < c; k++)
    if (!leaves[k]) deadEnds++;
  cout << c << ' ' << largest << ' ' << deadEnds << '\n';
}
