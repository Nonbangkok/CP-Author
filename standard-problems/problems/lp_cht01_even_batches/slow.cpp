// Naive reference for lp_cht01_even_batches: the O(N^2) dp that tries every
// start of the last batch. dp[j] is only reachable for j = 0 or j >= L.
// Fine for N <= 5,000; times out on the full cases (N = 2 * 10^5).
#include <bits/stdc++.h>
using namespace std;

typedef long long ll;

int main() {
  int n, L;
  ll T, C;
  if (scanf("%d %d %lld %lld", &n, &L, &T, &C) != 4) return 0;
  vector<ll> S(n + 1, 0);
  for (int i = 1; i <= n; i++) {
    ll a;
    scanf("%lld", &a);
    S[i] = S[i - 1] + a;
  }
  const ll INF = LLONG_MAX;
  vector<ll> dp(n + 1, INF);
  dp[0] = 0;
  for (int i = L; i <= n; i++)
    for (int j = 0; j <= i - L; j++) {
      if (dp[j] == INF) continue;
      ll w = S[i] - S[j] - T;
      dp[i] = min(dp[i], dp[j] + w * w + C);
    }
  printf("%lld\n", dp[n]);
}
