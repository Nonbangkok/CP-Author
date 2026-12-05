// Naive reference for lp_dcdp02_sewing_strips: the O(N^3) interval dp that
// tries every last seam k of every interval. Fine for N <= 500; times out on
// the full cases (N = 3,000).
#include <bits/stdc++.h>
using namespace std;

typedef long long ll;

int main() {
  int n;
  if (scanf("%d", &n) != 1) return 0;
  vector<ll> S(n + 1, 0);
  for (int i = 1; i <= n; i++) {
    ll a;
    scanf("%lld", &a);
    S[i] = S[i - 1] + a;
  }
  vector<vector<ll>> dp(n + 2, vector<ll>(n + 2, 0));
  for (int len = 2; len <= n; len++)
    for (int l = 1; l + len - 1 <= n; l++) {
      int r = l + len - 1;
      ll best = LLONG_MAX;
      for (int k = l; k < r; k++) best = min(best, dp[l][k] + dp[k + 1][r]);
      dp[l][r] = best + (ll)len * (S[r] - S[l - 1]);
    }
  printf("%lld\n", dp[1][n]);
}
