// Reference for lp_hld02_irrigation: heavy-light decomposition rooted at
// field 1 (two explicit-stack passes, as in hld01), and a lazy segment tree
// over the HLD order whose tag (A, B) means "add A + B * p to the field at
// position p". Tags add up, and a node's sum grows by
// A * len + B * (sum of its positions).
//   - "2 u x": the zone of u is the range [pos[u], pos[u] + sz[u] - 1], tag (x, 0).
//   - "3 u v": climb by heads and add up the chain ranges.
//   - "1 u v x d": the field t steps from u gets x + t * d. Climbing by heads
//     gives chain ranges from the u end and from the v end. On a u-end range
//     [pos[head], pos[w]] the walk goes from pos[w] down to pos[head], so the
//     field at p is t = before + (pos[w] - p) steps from u: tag
//     (x + d * (before + pos[w]), -d). A v-end range is walked the other way:
//     the field at p is s = before_v + (pos[w] - p) steps from v, that is
//     k - 1 - s steps from u, where k is the number of fields on the path:
//     tag (x + d * (k - 1 - before_v - pos[w]), +d). The last range, on the
//     chain of the meeting point, belongs to the deeper end's side.
// All tags stay below 2.1 * 10^13 in size and every sum below 1.02 * 10^18,
// so long long is enough (see the statement's bounds).
#include <bits/stdc++.h>
using namespace std;

int n;
vector<long long> sum_, tagA, tagB;

void applyTag(int v, int tl, int tr, long long A, long long B) {
  long long len = tr - tl + 1;
  long long posSum = (long long)(tl + tr) * len / 2;
  sum_[v] += A * len + B * posSum;
  tagA[v] += A;
  tagB[v] += B;
}

void push(int v, int tl, int tr) {
  if (tagA[v] != 0 || tagB[v] != 0) {
    int tm = (tl + tr) / 2;
    applyTag(2 * v, tl, tm, tagA[v], tagB[v]);
    applyTag(2 * v + 1, tm + 1, tr, tagA[v], tagB[v]);
    tagA[v] = tagB[v] = 0;
  }
}

void update(int v, int tl, int tr, int l, int r, long long A, long long B) {
  if (r < tl || tr < l) return;
  if (l <= tl && tr <= r) {
    applyTag(v, tl, tr, A, B);
    return;
  }
  push(v, tl, tr);
  int tm = (tl + tr) / 2;
  update(2 * v, tl, tm, l, r, A, B);
  update(2 * v + 1, tm + 1, tr, l, r, A, B);
  sum_[v] = sum_[2 * v] + sum_[2 * v + 1];
}

long long query(int v, int tl, int tr, int l, int r) {
  if (r < tl || tr < l) return 0;
  if (l <= tl && tr <= r) return sum_[v];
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

  sum_.assign(4 * n, 0);
  tagA.assign(4 * n, 0);
  tagB.assign(4 * n, 0);

  string out;
  vector<pair<int, int>> fromU, fromV;  // chain ranges as (pos of the deeper end, pos of the upper end)
  while (q--) {
    int type;
    cin >> type;
    if (type == 2) {
      int u;
      long long x;
      cin >> u >> x;
      update(1, 0, n - 1, pos[u], pos[u] + sz[u] - 1, x, 0);
    } else if (type == 3) {
      int u, v;
      cin >> u >> v;
      long long s = 0;
      while (head[u] != head[v]) {
        if (dep[head[u]] < dep[head[v]]) swap(u, v);
        s += query(1, 0, n - 1, pos[head[u]], pos[u]);
        u = par[head[u]];
      }
      if (dep[u] > dep[v]) swap(u, v);
      s += query(1, 0, n - 1, pos[u], pos[v]);
      out += to_string(s);
      out += '\n';
    } else {
      int u, v;
      long long x, d;
      cin >> u >> v >> x >> d;
      fromU.clear();
      fromV.clear();
      while (head[u] != head[v]) {
        if (dep[head[u]] >= dep[head[v]]) {
          fromU.push_back({pos[u], pos[head[u]]});
          u = par[head[u]];
        } else {
          fromV.push_back({pos[v], pos[head[v]]});
          v = par[head[v]];
        }
      }
      if (dep[u] >= dep[v]) fromU.push_back({pos[u], pos[v]});  // up from u's side to v
      else fromV.push_back({pos[v], pos[u]});                   // up from v's side to u
      long long k = 0;
      for (auto [bot, top] : fromU) k += bot - top + 1;
      for (auto [bot, top] : fromV) k += bot - top + 1;
      long long before = 0;
      for (auto [bot, top] : fromU) {
        update(1, 0, n - 1, top, bot, x + d * (before + bot), -d);
        before += bot - top + 1;
      }
      before = 0;
      for (auto [bot, top] : fromV) {
        update(1, 0, n - 1, top, bot, x + d * (k - 1 - before - bot), d);
        before += bot - top + 1;
      }
    }
  }
  cout << out;
}
