// Naive for lp_scc02_treasure_walk: reachability from every spot, then a
// fresh DP for every start. Districts come from walking forward and backward
// from each spot (explicit stacks): a spot's district is what both walks
// meet, named by its smallest spot. A district that can reach another one
// reaches strictly more spots, so sorting spots by how many they reach puts
// every district after all the districts it leads to. For each start s the
// DP is rebuilt over the spots s reaches. O(N (N + M)): fine for N, M <= 3,000,
// times out at 10^5.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, m, k;
  cin >> n >> m >> k;
  vector<long long> r(n + 1);
  for (int v = 1; v <= n; v++) cin >> r[v];
  vector<char> isExit(n + 1, 0);
  for (int i = 0; i < k; i++) {
    int e;
    cin >> e;
    isExit[e] = 1;
  }
  vector<int> ea(m), eb(m);
  for (int i = 0; i < m; i++) cin >> ea[i] >> eb[i];
  auto csr = [&](const vector<int>& from, const vector<int>& to, vector<int>& start, vector<int>& adj) {
    start.assign(n + 2, 0);
    adj.assign(max(m, 1), 0);
    for (int i = 0; i < m; i++) start[from[i] + 1]++;
    for (int v = 1; v <= n + 1; v++) start[v] += start[v - 1];
    vector<int> fill(start.begin(), start.end());
    for (int i = 0; i < m; i++) adj[fill[from[i]]++] = to[i];
  };
  vector<int> fs, fa, bs, ba;
  csr(ea, eb, fs, fa);
  csr(eb, ea, bs, ba);

  vector<int> st(n + 1);
  auto walk = [&](int u, const vector<int>& start, const vector<int>& adj, vector<int>& mark, int stamp) {
    int top = 0, cnt = 1;
    mark[u] = stamp;
    st[top++] = u;
    while (top > 0) {
      int x = st[--top];
      for (int e = start[x]; e < start[x + 1]; e++) {
        int y = adj[e];
        if (mark[y] != stamp) {
          mark[y] = stamp;
          st[top++] = y;
          cnt++;
        }
      }
    }
    return cnt;
  };

  vector<int> inF(n + 1, 0), inB(n + 1, 0), reach(n + 1), rep(n + 1);
  for (int u = 1; u <= n; u++) {
    reach[u] = walk(u, fs, fa, inF, u);
    walk(u, bs, ba, inB, u);
    rep[u] = u;
    for (int v = 1; v <= n; v++)
      if (inF[v] == u && inB[v] == u) {
        rep[u] = v;
        break;
      }
  }
  vector<long long> val(n + 1, 0);
  vector<char> repExit(n + 1, 0);
  for (int v = 1; v <= n; v++) {
    val[rep[v]] += r[v];
    if (isExit[v]) repExit[rep[v]] = 1;
  }
  vector<int> byReach(n);
  iota(byReach.begin(), byReach.end(), 1);
  stable_sort(byReach.begin(), byReach.end(), [&](int a, int b) { return reach[a] < reach[b]; });

  vector<int> inS(n + 1, 0);
  vector<long long> tail(n + 1);
  string out;
  for (int s = 1; s <= n; s++) {
    walk(s, fs, fa, inS, s);
    for (int x : byReach)
      if (inS[x] == s) tail[rep[x]] = repExit[rep[x]] ? 0 : -1;
    for (int x : byReach) {
      if (inS[x] != s) continue;
      int a = rep[x];
      for (int e = fs[x]; e < fs[x + 1]; e++) {
        int b = rep[fa[e]];
        if (b != a && tail[b] >= 0) tail[a] = max(tail[a], val[b] + tail[b]);
      }
    }
    int a = rep[s];
    out += to_string(tail[a] >= 0 ? val[a] + tail[a] : -1);
    out += '\n';
  }
  cout << out;
}
