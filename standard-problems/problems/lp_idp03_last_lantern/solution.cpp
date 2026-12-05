// Reference for lp_idp03_last_lantern. Pad the row with a value-0 lantern at
// each end (positions 0 and N + 1) that never goes out. dp[l][r] = the most
// points for putting out every lantern of l..r while l - 1 and r + 1 are
// still lit. Choose the lantern k of l..r that goes out LAST: until then k
// keeps l..k-1 and k+1..r apart, and when it goes out its neighbours are
// exactly l - 1 and r + 1. dp[l][r] = max over k of dp[l][k-1] + dp[k+1][r]
// + v[k] * (v[l-1] + v[r+1]), empty ranges are 0. About N^3 / 6 = 4.5 * 10^6
// steps for N = 300. One step gains up to 2 * 10^8 and the total reaches
// 5.97 * 10^10 (all 10^4): long long.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n;
  cin >> n;
  vector<long long> v(n + 2, 0);
  for (int i = 1; i <= n; i++) cin >> v[i];
  // dp[l][r] for 1 <= l, r <= n; dp[l][l - 1] and dp[r + 1][r] stay 0
  vector<vector<long long>> dp(n + 2, vector<long long>(n + 2, 0));
  for (int len = 1; len <= n; len++) {
    for (int l = 1; l + len - 1 <= n; l++) {
      int r = l + len - 1;
      long long side = v[l - 1] + v[r + 1];
      long long best = 0;
      for (int k = l; k <= r; k++)
        best = max(best, dp[l][k - 1] + dp[k + 1][r] + v[k] * side);
      dp[l][r] = best;
    }
  }
  cout << dp[1][n] << '\n';
}
