// Reference for lp_brg02_bridge_tolls.
// 1. Bridges by low-link in one iterative DFS, skipping only the bridge we
//    came in on (by number), so two bridges between the same islands are
//    never graph bridges.
// 2. Groups = 2-edge-connected components: flood fill without crossing any
//    graph bridge. Shrinking every group to one node leaves a tree (the
//    bridge tree) whose edges are exactly the graph bridges.
// 3. A graph bridge is unavoidable for job (u, v, w) exactly when removing it
//    cuts u from v or from w, i.e. when it lies on the tree path u-v or u-w.
//    The union of those two paths is the smallest subtree holding all three
//    groups, and its edge count is (d(u,v) + d(v,w) + d(u,w)) / 2, which is
//    dep[u] + dep[v] + dep[w] - dep[lca(u,v)] - dep[lca(v,w)] - dep[lca(u,w)].
// LCA by binary lifting over the bridge tree. Everything is iterative.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, m, q;
  cin >> n >> m >> q;
  vector<int> ea(m), eb(m), start(n + 2, 0);
  for (int i = 0; i < m; i++) {
    cin >> ea[i] >> eb[i];
    start[ea[i] + 1]++;
    start[eb[i] + 1]++;
  }
  for (int v = 1; v <= n + 1; v++) start[v] += start[v - 1];
  vector<int> to(2 * m), id(2 * m), fill(start.begin(), start.end());
  for (int i = 0; i < m; i++) {
    to[fill[ea[i]]] = eb[i], id[fill[ea[i]]++] = i;
    to[fill[eb[i]]] = ea[i], id[fill[eb[i]]++] = i;
  }

  // 1. bridges
  vector<int> tin(n + 1, 0), low(n + 1, 0), pe(n + 1, -1), it(n + 1, 0), st;
  vector<char> isBridge(m, 0);
  int timer = 0;
  tin[1] = low[1] = ++timer;
  it[1] = start[1];
  st.push_back(1);
  while (!st.empty()) {
    int u = st.back();
    if (it[u] < start[u + 1]) {
      int k = it[u]++;
      int v = to[k];
      if (id[k] == pe[u]) continue;
      if (!tin[v]) {
        tin[v] = low[v] = ++timer;
        pe[v] = id[k];
        it[v] = start[v];
        st.push_back(v);
      } else {
        low[u] = min(low[u], tin[v]);
      }
    } else {
      st.pop_back();
      if (st.empty()) break;
      int p = st.back();
      low[p] = min(low[p], low[u]);
      if (low[u] > tin[p]) isBridge[pe[u]] = 1;
    }
  }

  // 2. groups, without crossing a graph bridge
  vector<int> comp(n + 1, -1);
  int k = 0;
  for (int s = 1; s <= n; s++) {
    if (comp[s] != -1) continue;
    comp[s] = k;
    st.push_back(s);
    while (!st.empty()) {
      int u = st.back();
      st.pop_back();
      for (int j = start[u]; j < start[u + 1]; j++)
        if (!isBridge[id[j]] && comp[to[j]] == -1) {
          comp[to[j]] = k;
          st.push_back(to[j]);
        }
    }
    k++;
  }
  vector<vector<int>> tree(k);
  for (int i = 0; i < m; i++)
    if (isBridge[i]) {
      tree[comp[ea[i]]].push_back(comp[eb[i]]);
      tree[comp[eb[i]]].push_back(comp[ea[i]]);
    }

  // 3. depths and binary lifting on the bridge tree (BFS from group 0)
  int LOG = 1;
  while ((1 << LOG) < k) LOG++;
  vector<vector<int>> up(LOG + 1, vector<int>(k, 0));
  vector<int> dep(k, -1), bfs;
  bfs.reserve(k);
  dep[0] = 0;
  bfs.push_back(0);
  for (int h = 0; h < (int)bfs.size(); h++) {
    int x = bfs[h];
    for (int y : tree[x])
      if (dep[y] == -1) {
        dep[y] = dep[x] + 1;
        up[0][y] = x;
        bfs.push_back(y);
      }
  }
  for (int j = 1; j <= LOG; j++)
    for (int x = 0; x < k; x++) up[j][x] = up[j - 1][up[j - 1][x]];
  auto lca = [&](int a, int b) {
    if (dep[a] < dep[b]) swap(a, b);
    int diff = dep[a] - dep[b];
    for (int j = 0; diff; j++, diff >>= 1)
      if (diff & 1) a = up[j][a];
    if (a == b) return a;
    for (int j = LOG; j >= 0; j--)
      if (up[j][a] != up[j][b]) {
        a = up[j][a];
        b = up[j][b];
      }
    return up[0][a];
  };

  string out;
  out.reserve((size_t)q * 7);
  for (int i = 0; i < q; i++) {
    int u, v, w;
    cin >> u >> v >> w;
    int a = comp[u], b = comp[v], c = comp[w];
    int ans = dep[a] + dep[b] + dep[c] - dep[lca(a, b)] - dep[lca(b, c)] - dep[lca(a, c)];
    out += to_string(ans);
    out += '\n';
  }
  cout << out;
}
