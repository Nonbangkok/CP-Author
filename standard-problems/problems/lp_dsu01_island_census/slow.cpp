// Naive: keep the bridges as an adjacency list and answer every query by a
// fresh BFS (type 2: the group of u; type 3: all islands, counting groups).
// O(N + bridges) per query: fine for N, Q <= 5,000, times out on the last
// subtask where the groups are large and the queries many.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, q;
  cin >> n >> q;
  vector<long long> p(n + 1);
  for (int i = 1; i <= n; i++) cin >> p[i];
  vector<vector<int>> adj(n + 1);
  vector<int> seen(n + 1, 0), bfs;
  bfs.reserve(n);
  int stamp = 0;
  auto explore = [&](int s, long long &sum) {  // marks s's group with stamp, returns its size
    bfs.clear();
    bfs.push_back(s);
    seen[s] = stamp;
    sum = 0;
    for (size_t h = 0; h < bfs.size(); h++) {
      int u = bfs[h];
      sum += p[u];
      for (int v : adj[u])
        if (seen[v] != stamp) {
          seen[v] = stamp;
          bfs.push_back(v);
        }
    }
    return (int)bfs.size();
  };
  while (q--) {
    int type;
    cin >> type;
    if (type == 1) {
      int u, v;
      cin >> u >> v;
      adj[u].push_back(v);
      adj[v].push_back(u);
    } else if (type == 2) {
      int u;
      cin >> u;
      stamp++;
      long long sum;
      int size = explore(u, sum);
      cout << size << ' ' << sum << '\n';
    } else {
      stamp++;
      int groups = 0;
      long long sum;
      for (int s = 1; s <= n; s++)
        if (seen[s] != stamp) {
          explore(s, sum);
          groups++;
        }
      cout << groups << '\n';
    }
  }
}
