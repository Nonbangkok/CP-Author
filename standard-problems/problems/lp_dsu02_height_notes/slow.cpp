// Naive: keep the recorded notes as a graph (u -> v weight w, v -> u weight -w)
// and, for every note or question, BFS from u giving each reached marker its
// height relative to u. v reached: the note is checked against that value /
// the question is answered; v not reached: the note is recorded / UNKNOWN.
// Query "3 u": the largest height relative to u over everything the BFS reaches.
// O(N + notes) per operation: fine for N, Q <= 5,000, times out on the last subtask.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, q;
  cin >> n >> q;
  vector<vector<pair<int, long long>>> adj(n + 1);
  vector<int> seen(n + 1, 0), bfs;
  vector<long long> rel(n + 1, 0);
  bfs.reserve(n);
  int stamp = 0;
  auto relative = [&](int u, int v, long long &d) {  // true and d = h[v] - h[u] if v is reached
    stamp++;
    bfs.clear();
    bfs.push_back(u);
    seen[u] = stamp;
    rel[u] = 0;
    for (size_t h = 0; h < bfs.size(); h++) {
      int x = bfs[h];
      if (x == v) {
        d = rel[x];
        return true;
      }
      const auto &out = adj[x];
      for (size_t k = 0; k < out.size(); k++) {
        int y = out[k].first;
        if (seen[y] != stamp) {
          seen[y] = stamp;
          rel[y] = rel[x] + out[k].second;
          bfs.push_back(y);
        }
      }
    }
    return false;
  };
  while (q--) {
    int type, u, v;
    cin >> type >> u;
    if (type == 3) {
      long long d, best = 0;
      relative(u, 0, d);  // marker 0 does not exist: the BFS covers u's whole group
      for (int x : bfs) best = max(best, rel[x]);
      cout << best << '\n';
      continue;
    }
    cin >> v;
    long long d;
    bool known = relative(u, v, d);
    if (type == 1) {
      long long w;
      cin >> w;
      if (known) {
        if (d != w) cout << "CONFLICT\n";
      } else {
        adj[u].push_back({v, w});
        adj[v].push_back({u, -w});
      }
    } else {
      if (known)
        cout << d << '\n';
      else
        cout << "UNKNOWN\n";
    }
  }
}
