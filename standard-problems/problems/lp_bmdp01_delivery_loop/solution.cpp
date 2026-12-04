// Reference for lp_bmdp01_delivery_loop: TSP over subsets. dp[mask][last] =
// the least driving time that leaves the kitchen (shop 0), visits exactly the
// shops in mask (mask always holds shop 0) and stands at shop last. Masks only
// grow, so increasing numeric order is a valid order. The answer closes the
// loop: min over last of dp[full][last] + d[last][0]. O(2^N * N^2) time,
// O(2^N * N) memory. Totals stay below 1.5 * 10^7; long long anyway.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n;
  cin >> n;
  vector<vector<long long>> d(n, vector<long long>(n));
  for (auto &row : d)
    for (auto &x : row) cin >> x;
  const long long INF = LLONG_MAX / 4;
  int full = (1 << n) - 1;
  vector<vector<long long>> dp(1 << n, vector<long long>(n, INF));
  dp[1][0] = 0;  // at the kitchen, nothing else visited yet
  for (int mask = 1; mask <= full; mask++) {
    if (!(mask & 1)) continue;  // every route starts at shop 0
    for (int last = 0; last < n; last++) {
      long long cur = dp[mask][last];
      if (cur == INF) continue;
      for (int nxt = 0; nxt < n; nxt++) {
        if (mask & (1 << nxt)) continue;
        long long &to = dp[mask | (1 << nxt)][nxt];
        to = min(to, cur + d[last][nxt]);
      }
    }
  }
  long long best = INF;
  for (int last = 1; last < n; last++) best = min(best, dp[full][last] + d[last][0]);
  cout << best << '\n';
}
