// Reference for lp_eul03_parcel_hub: root the tree at 1 once, flatten it with an
// iterative DFS (tin = position in the DFS order, subtree of v = [tin[v],
// tout[v]]) and keep the parcels in a Fenwick tree over tin. For "2 r u":
//   r == u                    -> every parcel;
//   r strictly inside sub(u)  -> every parcel minus the subtree of the child c
//                                of u towards r (binary search on the
//                                children's tin, which the DFS order sorts);
//   otherwise                 -> the subtree of u itself.
// O((N + Q) log N), no recursion.
#include <bits/stdc++.h>
using namespace std;

struct Fenwick {
  int n;
  vector<long long> t;
  Fenwick(int n) : n(n), t(n + 1, 0) {}
  void add(int i, long long d) {
    for (; i <= n; i += i & -i) t[i] += d;
  }
  long long prefix(int i) const {
    long long s = 0;
    for (; i > 0; i -= i & -i) s += t[i];
    return s;
  }
  long long range(int l, int r) const { return prefix(r) - prefix(l - 1); }
};

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, q;
  cin >> n >> q;
  vector<long long> a(n + 1);
  for (int i = 1; i <= n; i++) cin >> a[i];
  vector<vector<int>> adj(n + 1);
  for (int i = 2; i <= n; i++) {
    int p;
    cin >> p;
    adj[i].push_back(p);
    adj[p].push_back(i);
  }
  vector<int> par(n + 1, 0), tin(n + 1), tout(n + 1), sz(n + 1, 1), order, st = {1};
  order.reserve(n);
  while (!st.empty()) {
    int u = st.back();
    st.pop_back();
    order.push_back(u);
    tin[u] = order.size();
    for (int v : adj[u])
      if (v != par[u]) {
        par[v] = u;
        st.push_back(v);
      }
  }
  for (int i = n - 1; i >= 1; i--) sz[par[order[i]]] += sz[order[i]];
  for (int v = 1; v <= n; v++) tout[v] = tin[v] + sz[v] - 1;
  vector<vector<int>> kidTin(n + 1), kid(n + 1);  // children of v sorted by tin
  for (int i = 1; i < n; i++) {
    int v = order[i];
    kidTin[par[v]].push_back(tin[v]);
    kid[par[v]].push_back(v);
  }
  Fenwick fw(n);
  for (int v = 1; v <= n; v++) fw.add(tin[v], a[v]);
  while (q--) {
    int type, x, y;
    cin >> type >> x >> y;
    if (type == 1) {
      fw.add(tin[x], y - a[x]);
      a[x] = y;
      continue;
    }
    int r = x, u = y;
    long long total = fw.prefix(n);
    if (r == u) {
      cout << total << '\n';
    } else if (tin[u] < tin[r] && tin[r] <= tout[u]) {
      const vector<int>& t = kidTin[u];
      int j = upper_bound(t.begin(), t.end(), tin[r]) - t.begin() - 1;  // last child starting at or before r
      int c = kid[u][j];
      cout << total - fw.range(tin[c], tout[c]) << '\n';
    } else {
      cout << fw.range(tin[u], tout[u]) << '\n';
    }
  }
}
