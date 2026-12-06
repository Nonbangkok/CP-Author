// Naive check for lp_cen02_beacon_glow: keep each post's power (0 = off) and
// answer every question with a BFS from v over the whole tree, adding up
// p_u - dist(u, v) over the lit beacons where that is at least 1. O(N) per
// question.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, q;
  cin >> n >> q;
  vector<vector<int>> adj(n + 1);
  for (int v = 2; v <= n; v++) {
    int p;
    cin >> p;
    adj[v].push_back(p);
    adj[p].push_back(v);
  }
  vector<long long> power(n + 1, 0);
  vector<int> dist(n + 1), bfs;
  while (q--) {
    int type, u;
    cin >> type >> u;
    if (type == 1) {
      cin >> power[u];
    } else if (type == 2) {
      power[u] = 0;
    } else {
      fill(dist.begin(), dist.end(), -1);
      bfs.assign(1, u);
      dist[u] = 0;
      long long cnt = 0, bright = 0;
      for (size_t i = 0; i < bfs.size(); i++) {
        int x = bfs[i];
        if (power[x] - dist[x] >= 1) {
          cnt++;
          bright += power[x] - dist[x];
        }
        for (int y : adj[x])
          if (dist[y] < 0) {
            dist[y] = dist[x] + 1;
            bfs.push_back(y);
          }
      }
      cout << cnt << ' ' << bright << '\n';
    }
  }
}
