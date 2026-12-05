// Reference for lp_bmdp02_shift_roster: assignment by popcount. dp[mask] = the
// least total for giving the first popcount(mask) staff exactly the shifts in
// mask. The next person is popcount(mask), so the person never needs to be in
// the state. Masks only grow, so increasing order works. O(2^N * N) time,
// O(2^N) memory. Totals stay below 1.7 * 10^7; long long anyway.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n;
  cin >> n;
  vector<vector<long long>> c(n, vector<long long>(n));
  for (auto &row : c)
    for (auto &x : row) cin >> x;
  const long long INF = LLONG_MAX / 4;
  vector<long long> dp(1 << n, INF);
  dp[0] = 0;
  for (int mask = 0; mask < (1 << n) - 1; mask++) {
    if (dp[mask] == INF) continue;
    int person = __builtin_popcount(mask);
    for (int shift = 0; shift < n; shift++) {
      if (mask & (1 << shift)) continue;
      long long &to = dp[mask | (1 << shift)];
      to = min(to, dp[mask] + c[person][shift]);
    }
  }
  cout << dp[(1 << n) - 1] << '\n';
}
