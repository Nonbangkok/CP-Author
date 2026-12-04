// Reference for lp_idp01_rice_sacks: interval DP by length. dp[l][r] = the
// least work to turn sacks l..r into one sack. The last pour joins l..k and
// k+1..r, and whatever the order, that pour moves every sack of l..r, so it
// costs sum(l..r) (prefix sums). About N^3 / 6 = 4.5 * 10^6 steps for
// N = 300. The answer reaches ~2.5 * 10^12 (all 10^9): long long.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n;
  cin >> n;
  vector<long long> pre(n + 1, 0);
  for (int i = 0; i < n; i++) {
    long long w;
    cin >> w;
    pre[i + 1] = pre[i] + w;
  }
  vector<vector<long long>> dp(n, vector<long long>(n, 0));  // length 1: 0
  for (int len = 2; len <= n; len++) {
    for (int l = 0; l + len - 1 < n; l++) {
      int r = l + len - 1;
      long long best = LLONG_MAX;
      for (int k = l; k < r; k++) best = min(best, dp[l][k] + dp[k + 1][r]);
      dp[l][r] = best + (pre[r + 1] - pre[l]);
    }
  }
  cout << dp[0][n - 1] << '\n';
}
