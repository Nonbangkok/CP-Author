// Reference for lp_hld01_watchtowers: heavy-light decomposition rooted at
// tower 1, then a bottom-up segment tree over the HLD order that keeps
// (max height, how many towers have it) for every node range.
//   Pass 1: DFS with an explicit stack gives order, parent and depth; sizes
//           come from walking that order backwards, and heavy[v] is the child
//           with the largest subtree.
//   Pass 2: a second explicit-stack DFS hands out pos[] and head[]; the heavy
//           child is pushed last so it is popped next and sits at pos + 1.
// A path query climbs by heads: each step takes the chain range
// [pos[head], pos[u]] of the end whose head is deeper, O(log N) chains, each
// an O(log N) segment-tree query. A height change is a point set.
// No recursion, so a 10^5-tower trail line is fine.
#include <bits/stdc++.h>
using namespace std;

struct Node {
  int mx, cnt;
};

Node merge(Node a, Node b) {
  if (a.mx != b.mx) return a.mx > b.mx ? a : b;
  return {a.mx, a.cnt + b.cnt};
}

int sizeP;
vector<Node> seg;

void setAt(int p, int x) {
  p += sizeP;
  seg[p] = {x, 1};
  for (p >>= 1; p >= 1; p >>= 1) seg[p] = merge(seg[2 * p], seg[2 * p + 1]);
}

Node query(int l, int r) {  // inclusive positions
  Node res = {0, 0};        // heights are >= 1, so (0, 0) is neutral
  for (l += sizeP, r += sizeP + 1; l < r; l >>= 1, r >>= 1) {
    if (l & 1) res = merge(res, seg[l++]);
    if (r & 1) res = merge(res, seg[--r]);
  }
  return res;
}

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

  // Pass 1: order, parent, depth, sizes, heavy child.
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

  // Pass 2: pos and head, heavy child right after its parent.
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

  sizeP = 1;
  while (sizeP < n) sizeP <<= 1;
  seg.assign(2 * sizeP, {0, 0});
  for (int v = 1; v <= n; v++) seg[sizeP + pos[v]] = {h[v], 1};
  for (int p = sizeP - 1; p >= 1; p--) seg[p] = merge(seg[2 * p], seg[2 * p + 1]);

  string out;
  while (q--) {
    int type, u, v;
    cin >> type >> u >> v;
    if (type == 1) {
      setAt(pos[u], v);
    } else {
      Node res = {0, 0};
      while (head[u] != head[v]) {
        if (dep[head[u]] < dep[head[v]]) swap(u, v);
        res = merge(res, query(pos[head[u]], pos[u]));
        u = par[head[u]];
      }
      if (dep[u] > dep[v]) swap(u, v);
      res = merge(res, query(pos[u], pos[v]));
      out += to_string(res.mx);
      out += ' ';
      out += to_string(res.cnt);
      out += '\n';
    }
  }
  cout << out;
}
