// Reference for lp_eul02_toll_sums: root the tree at 1 and let S(v) be the sum
// of the tolls on the path from the root to v. Changing the toll of u by d adds
// d to S of every town in the subtree of u, a contiguous range [tin, tout] of
// the DFS order: a Fenwick tree does the range add and the point query. Then
// path(u, v) = S(u) + S(v) - 2 S(l) + w(l) with l = lca(u, v) by binary
// lifting. O((N + Q) log N), no recursion.
#include <bits/stdc++.h>
using namespace std;

const int LOG = 17;  // 2^17 > 10^5
const int MAXN = 100001;
int up[LOG][MAXN];
int depth_[MAXN], tin[MAXN], tout[MAXN];
long long w[MAXN], base[MAXN], fw[MAXN];
int n;

void add(int i, long long d) {
  for (; i <= n; i += i & -i) fw[i] += d;
}
long long prefix(int i) {
  long long s = 0;
  for (; i > 0; i -= i & -i) s += fw[i];
  return s;
}
long long S(int v) { return base[v] + prefix(tin[v]); }

int lca(int u, int v) {
  if (depth_[u] < depth_[v]) swap(u, v);
  int diff = depth_[u] - depth_[v];
  for (int k = 0; k < LOG; k++)
    if (diff >> k & 1) u = up[k][u];
  if (u == v) return u;
  for (int k = LOG - 1; k >= 0; k--)
    if (up[k][u] != up[k][v]) {
      u = up[k][u];
      v = up[k][v];
    }
  return up[0][u];
}

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int q;
  cin >> n >> q;
  for (int i = 1; i <= n; i++) cin >> w[i];
  vector<vector<int>> adj(n + 1);
  for (int i = 2; i <= n; i++) {
    int p;
    cin >> p;
    adj[i].push_back(p);
    adj[p].push_back(i);
  }
  vector<int> order, st = {1};
  order.reserve(n);
  up[0][1] = 1;
  base[1] = w[1];
  while (!st.empty()) {
    int u = st.back();
    st.pop_back();
    order.push_back(u);
    tin[u] = order.size();
    for (int v : adj[u])
      if (v != up[0][u]) {      // up[0][1] = 1 is never a neighbour of 1
        up[0][v] = u;
        depth_[v] = depth_[u] + 1;
        base[v] = base[u] + w[v];
        st.push_back(v);
      }
  }
  vector<int> sz(n + 1, 1);
  for (int i = n - 1; i >= 1; i--) sz[up[0][order[i]]] += sz[order[i]];
  for (int v = 1; v <= n; v++) tout[v] = tin[v] + sz[v] - 1;
  for (int k = 1; k < LOG; k++)
    for (int v = 1; v <= n; v++) up[k][v] = up[k - 1][up[k - 1][v]];
  while (q--) {
    int type, u, v;
    cin >> type >> u >> v;
    if (type == 1) {
      long long d = v - w[u];
      w[u] = v;
      add(tin[u], d);           // S += d on [tin[u], tout[u]]
      add(tout[u] + 1, -d);
    } else {
      int l = lca(u, v);
      cout << S(u) + S(v) - 2 * S(l) + w[l] << '\n';
    }
  }
}
