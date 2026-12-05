// Reference for lp_topo02_quest_routes: DP over a topological order (Kahn).
// best[v] = the largest reward of a route 1 -> ... -> v, ways[v] = how many
// routes reach that largest reward (mod 10^9 + 7); -1 = v not reachable from 1.
// Push along each edge u -> v once u is final: a larger total replaces the
// pair, an equal total adds the counts. Totals reach 2 * 10^11 (long long).
// O(N + M), no recursion.
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1000000007;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, m;
  cin >> n >> m;
  vector<long long> reward(n + 1);
  for (int i = 1; i <= n; i++) cin >> reward[i];
  vector<vector<int>> adj(n + 1);
  vector<int> indeg(n + 1, 0);
  for (int i = 0; i < m; i++) {
    int u, v;
    cin >> u >> v;
    adj[u].push_back(v);
    indeg[v]++;
  }
  vector<long long> best(n + 1, -1), ways(n + 1, 0);
  best[1] = reward[1];
  ways[1] = 1;
  vector<int> queue_;
  queue_.reserve(n);
  for (int v = 1; v <= n; v++)
    if (indeg[v] == 0) queue_.push_back(v);
  for (size_t head = 0; head < queue_.size(); head++) {
    int u = queue_[head];
    for (int v : adj[u]) {
      if (best[u] >= 0) {
        long long cand = best[u] + reward[v];
        if (cand > best[v]) {
          best[v] = cand;
          ways[v] = ways[u];
        } else if (cand == best[v]) {
          ways[v] = (ways[v] + ways[u]) % MOD;
        }
      }
      if (--indeg[v] == 0) queue_.push_back(v);
    }
  }
  if (best[n] < 0)
    cout << -1 << '\n';
  else
    cout << best[n] << ' ' << ways[n] << '\n';
}
