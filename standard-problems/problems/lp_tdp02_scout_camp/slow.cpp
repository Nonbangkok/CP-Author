// Naive for lp_tdp02_scout_camp: the same subtree knapsack, but every table has
// K + 1 slots and every merge runs both loops over all of 1..K whatever the
// real subtree sizes are (impossible sizes hold NEG). O(N * K^2): fine for
// N <= 200, times out on the last subtask (its first case has N = 2,000 and
// K = 1,500).
#include <bits/stdc++.h>
using namespace std;

const long long NEG = LLONG_MIN / 4;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, k;
  cin >> n >> k;
  vector<long long> a(n + 1);
  for (int i = 1; i <= n; i++) cin >> a[i];
  vector<int> par(n + 1, 0);
  vector<vector<int>> children(n + 1);
  for (int i = 2; i <= n; i++) {
    cin >> par[i];
    children[par[i]].push_back(i);
  }
  vector<int> order = {1};
  for (int i = 0; i < (int)order.size(); i++)
    for (int c : children[order[i]]) order.push_back(c);

  vector<vector<long long>> dp(n + 1, vector<long long>(k + 1, NEG));
  for (int v = 1; v <= n; v++) dp[v][1] = a[v];
  for (int i = n - 1; i >= 1; i--) {
    int c = order[i], p = par[c];
    vector<long long> merged = dp[p];
    for (int x = 1; x <= k; x++)
      for (int y = 1; x + y <= k; y++)
        if (dp[p][x] != NEG && dp[c][y] != NEG)
          merged[x + y] = max(merged[x + y], dp[p][x] + dp[c][y]);
    dp[p] = merged;
  }
  cout << dp[1][k] << '\n';
}
