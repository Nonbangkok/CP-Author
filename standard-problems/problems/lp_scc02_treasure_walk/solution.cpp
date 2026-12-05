// Reference for lp_scc02_treasure_walk: Tarjan's low-link, iterative, then a
// DP over the condensation. Tarjan finishes a district only after every
// district it can reach, so district ids come out in reverse topological
// order and one pass in increasing id sees every successor first.
// best[k] = val[k] + the best of (0 if district k has an exit) and best of
// every district one road away; -1 marks "no exit reachable".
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
  vector<vector<int>> g(n + 1);
  for (int i = 0; i < m; i++) {
    int a, b;
    cin >> a >> b;
    g[a].push_back(b);
  }

  vector<int> idx(n + 1, 0), low(n + 1, 0), comp(n + 1, -1), nxt(n + 1, 0);
  vector<int> call, tst;
  int timer = 0, c = 0;
  for (int s = 1; s <= n; s++) {
    if (idx[s]) continue;
    idx[s] = low[s] = ++timer;
    tst.push_back(s);
    call.push_back(s);
    while (!call.empty()) {
      int u = call.back();
      if (nxt[u] < (int)g[u].size()) {
        int v = g[u][nxt[u]++];
        if (!idx[v]) {
          idx[v] = low[v] = ++timer;
          tst.push_back(v);
          call.push_back(v);
        } else if (comp[v] == -1) {
          low[u] = min(low[u], idx[v]);   // v is still on Tarjan's stack
        }
      } else {
        call.pop_back();
        if (!call.empty()) low[call.back()] = min(low[call.back()], low[u]);
        if (low[u] == idx[u]) {
          while (true) {
            int w = tst.back();
            tst.pop_back();
            comp[w] = c;
            if (w == u) break;
          }
          c++;
        }
      }
    }
  }

  vector<vector<int>> members(c);
  for (int v = 1; v <= n; v++) members[comp[v]].push_back(v);
  vector<long long> best(c, -1);
  for (int id = 0; id < c; id++) {
    long long val = 0, tail = -1;
    for (int u : members[id]) {
      val += r[u];
      if (isExit[u]) tail = max(tail, 0LL);
      for (int v : g[u])
        if (comp[v] != id) tail = max(tail, best[comp[v]]);   // comp[v] < id: already final
    }
    if (tail >= 0) best[id] = val + tail;
  }

  string out;
  out.reserve((size_t)n * 12);
  for (int v = 1; v <= n; v++) {
    out += to_string(best[comp[v]]);
    out += '\n';
  }
  cout << out;
}
