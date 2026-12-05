// Reference for lp_hld03_lamp_paths: heavy-light decomposition rooted at
// lamp 1 (two explicit-stack passes, as in hld01), and a lazy segment tree
// over the HLD order that keeps how many lamps are lit in each node range,
// with a flip tag: flipping a range turns cnt into len - cnt, and two
// pending flips cancel.
//   - "1 u v": climb by heads and flip every chain range on the path.
//   - "2 u":   the subtree of u is the range [pos[u], pos[u] + sz[u] - 1].
//   - "3 u v": climb by heads and add up the lit counts of the chain ranges.
// O(log^2 N) per path operation, O(log N) per subtree flip, no deep recursion.
#include <bits/stdc++.h>
using namespace std;

int n;
vector<int> cnt;
vector<char> flip;

void applyFlip(int v, int tl, int tr) {
  cnt[v] = (tr - tl + 1) - cnt[v];
  flip[v] ^= 1;
}

void push(int v, int tl, int tr) {
  if (flip[v]) {
    int tm = (tl + tr) / 2;
    applyFlip(2 * v, tl, tm);
    applyFlip(2 * v + 1, tm + 1, tr);
    flip[v] = 0;
  }
}

void update(int v, int tl, int tr, int l, int r) {
  if (r < tl || tr < l) return;
  if (l <= tl && tr <= r) {
    applyFlip(v, tl, tr);
    return;
  }
  push(v, tl, tr);
  int tm = (tl + tr) / 2;
  update(2 * v, tl, tm, l, r);
  update(2 * v + 1, tm + 1, tr, l, r);
  cnt[v] = cnt[2 * v] + cnt[2 * v + 1];
}

int query(int v, int tl, int tr, int l, int r) {
  if (r < tl || tr < l) return 0;
  if (l <= tl && tr <= r) return cnt[v];
  push(v, tl, tr);
  int tm = (tl + tr) / 2;
  return query(2 * v, tl, tm, l, r) + query(2 * v + 1, tm + 1, tr, l, r);
}

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int q;
  cin >> n >> q;
  vector<vector<int>> adj(n + 1);
  for (int i = 2; i <= n; i++) {
    int p;
    cin >> p;
    adj[i].push_back(p);
    adj[p].push_back(i);
  }

  vector<int> par(n + 1, 0), dep(n + 1, 0), order;
  order.reserve(n);
  vector<int> st = {1};
  while (!st.empty()) {
    int u = st.back();
    st.pop_back();
    order.push_back(u);
    for (int v : adj[u])
      if (v != par[u]) {
        par[v] = u;
        dep[v] = dep[u] + 1;
        st.push_back(v);
      }
  }
  vector<int> sz(n + 1, 1), heavy(n + 1, 0);
  for (int i = n - 1; i >= 1; i--) sz[par[order[i]]] += sz[order[i]];
  for (int i = 1; i < n; i++) {
    int v = order[i], p = par[v];
    if (heavy[p] == 0 || sz[v] > sz[heavy[p]]) heavy[p] = v;
  }
  vector<int> pos(n + 1), head(n + 1);
  int cur = 0;
  head[1] = 1;
  st.assign(1, 1);
  while (!st.empty()) {
    int u = st.back();
    st.pop_back();
    pos[u] = cur++;
    for (int v : adj[u])
      if (v != par[u] && v != heavy[u]) {
        head[v] = v;
        st.push_back(v);
      }
    if (heavy[u]) {
      head[heavy[u]] = head[u];
      st.push_back(heavy[u]);
    }
  }

  cnt.assign(4 * n, 0);
  flip.assign(4 * n, 0);

  string out;
  while (q--) {
    int type, u, v = 0;
    cin >> type >> u;
    if (type != 2) cin >> v;
    if (type == 2) {
      update(1, 0, n - 1, pos[u], pos[u] + sz[u] - 1);
      continue;
    }
    int lit = 0;
    while (head[u] != head[v]) {
      if (dep[head[u]] < dep[head[v]]) swap(u, v);
      if (type == 1) update(1, 0, n - 1, pos[head[u]], pos[u]);
      else lit += query(1, 0, n - 1, pos[head[u]], pos[u]);
      u = par[head[u]];
    }
    if (dep[u] > dep[v]) swap(u, v);
    if (type == 1) {
      update(1, 0, n - 1, pos[u], pos[v]);
    } else {
      lit += query(1, 0, n - 1, pos[u], pos[v]);
      out += to_string(lit);
      out += '\n';
    }
  }
  cout << out;
}
