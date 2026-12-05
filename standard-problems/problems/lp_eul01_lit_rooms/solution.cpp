// Reference for lp_eul01_lit_rooms: flatten the tree with an iterative DFS
// (tin = position in the DFS order, counted from 1), so the subtree of u is the
// range [tin[u], tin[u] + sz[u] - 1]. Two Fenwick trees over tin: the number of
// lit lamps and their total power. O((N + Q) log N), no recursion.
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
  vector<long long> w(n + 1);
  for (int i = 1; i <= n; i++) cin >> w[i];
  vector<vector<int>> child(n + 1);
  vector<int> par(n + 1, 0);
  for (int i = 2; i <= n; i++) {
    cin >> par[i];
    child[par[i]].push_back(i);
  }
  vector<int> tin(n + 1), sz(n + 1, 1), order;
  order.reserve(n);
  vector<int> st = {1};
  while (!st.empty()) {
    int u = st.back();
    st.pop_back();
    order.push_back(u);
    tin[u] = order.size();
    for (int v : child[u]) st.push_back(v);
  }
  for (int i = n - 1; i >= 1; i--) sz[par[order[i]]] += sz[order[i]];
  Fenwick cnt(n), sum(n);
  vector<bool> on(n + 1, true);
  for (int v = 1; v <= n; v++) {
    cnt.add(tin[v], 1);
    sum.add(tin[v], w[v]);
  }
  while (q--) {
    int type, u;
    cin >> type >> u;
    if (type == 1) {
      long long x;
      cin >> x;
      if (on[u]) sum.add(tin[u], x - w[u]);
      w[u] = x;
    } else if (type == 2) {
      int s = on[u] ? -1 : 1;
      cnt.add(tin[u], s);
      sum.add(tin[u], s * w[u]);
      on[u] = !on[u];
    } else {
      int l = tin[u], r = tin[u] + sz[u] - 1;
      cout << cnt.range(l, r) << ' ' << sum.range(l, r) << '\n';
    }
  }
}
