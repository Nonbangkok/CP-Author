// Naive: build the topological order by scanning all N quests for one whose
// in-degree has dropped to 0 (O(N) per pick, O(N^2 + M) in all), then run the
// same (best, ways) DP along that order. Fine for N <= 2,000 (where routes are
// far too many to list one by one), times out on the last subtask.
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
  vector<char> done(n + 1, 0);
  vector<int> order;
  for (int step = 0; step < n; step++) {
    int pick = -1;
    for (int v = 1; v <= n; v++)
      if (!done[v] && indeg[v] == 0) {
        pick = v;
        break;
      }
    done[pick] = 1;  // the graph is acyclic, so some quest is always free
    order.push_back(pick);
    for (int v : adj[pick]) indeg[v]--;
  }
  vector<long long> best(n + 1, -1), ways(n + 1, 0);
  best[1] = reward[1];
  ways[1] = 1;
  for (int u : order) {
    if (best[u] < 0) continue;
    for (int v : adj[u]) {
      long long cand = best[u] + reward[v];
      if (cand > best[v]) {
        best[v] = cand;
        ways[v] = ways[u];
      } else if (cand == best[v]) {
        ways[v] = (ways[v] + ways[u]) % MOD;
      }
    }
  }
  if (best[n] < 0)
    cout << -1 << '\n';
  else
    cout << best[n] << ' ' << ways[n] << '\n';
}
