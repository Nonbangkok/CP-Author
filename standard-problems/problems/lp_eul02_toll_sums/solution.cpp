// Reference for lp_eul02_toll_sums: root the tree at town 1 and let S(v) be the
// sum of the tolls on the path from town 1 to v. The district of u is its
// subtree, a contiguous range [tin, tout] of the DFS order.
//   - Changing the toll of u by d adds d to S on [tin[u], tout[u]].
//   - Raising every toll in the district of u by x adds
//     x * (depth[v] - depth[u] + 1) to S(v) for every v there: a range add of
//     a line in depth[v]. Two range-add / point-query Fenwick trees hold the
//     coefficient of depth[v] (kd) and the constant (kc).
// The current toll of u is S(u) - S(parent(u)), and
// path(u, v) = S(u) + S(v) - S(l) - S(parent(l)) with l = lca(u, v) by binary
// lifting (S(parent(1)) = 0). O((N + Q) log N), no recursion.
#include <bits/stdc++.h>
using namespace std;

const int LOG = 17;  // 2^17 > 10^5
const int MAXN = 100001;
int up[LOG][MAXN];
int depth_[MAXN], tin[MAXN], tout[MAXN];
long long w[MAXN], base[MAXN], kd[MAXN], kc[MAXN];
int n;

void add(long long* f, int i, long long d) {
  for (; i <= n; i += i & -i) f[i] += d;
}
long long prefix(const long long* f, int i) {
  long long s = 0;
  for (; i > 0; i -= i & -i) s += f[i];
  return s;
}
void rangeAdd(long long* f, int l, int r, long long d) {  // + d on [l, r]
  add(f, l, d);
  add(f, r + 1, -d);
}
long long S(int v) { return base[v] + prefix(kd, tin[v]) * depth_[v] + prefix(kc, tin[v]); }
long long Sparent(int v) { return v == 1 ? 0 : S(up[0][v]); }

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
    if (type == 1) {             // set the toll of u to v: S += d on the district of u
      long long d = v - (S(u) - Sparent(u));
      rangeAdd(kc, tin[u], tout[u], d);
    } else if (type == 3) {      // raise the district of u by v: S += v * (depth - depth[u] + 1)
      rangeAdd(kd, tin[u], tout[u], v);
      rangeAdd(kc, tin[u], tout[u], (long long)v * (1 - depth_[u]));
    } else {
      int l = lca(u, v);
      cout << S(u) + S(v) - S(l) - Sparent(l) << '\n';
    }
  }
}
