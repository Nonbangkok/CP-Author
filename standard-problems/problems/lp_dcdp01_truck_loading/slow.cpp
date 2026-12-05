// Naive reference for lp_dcdp01_truck_loading: the O(K * N^2) layer dp that
// tries every start of the last truck. A truck over the capacity U is
// impossible (INF). Fine for N <= 2,000; times out on the full cases
// (N = 10^5).
#include <bits/stdc++.h>
using namespace std;

typedef long long ll;

int main() {
  int n, K;
  ll U;
  if (scanf("%d %d %lld", &n, &K, &U) != 3) return 0;
  vector<ll> S(n + 1, 0);
  for (int i = 1; i <= n; i++) {
    ll a;
    scanf("%lld", &a);
    S[i] = S[i - 1] + a;
  }
  const ll INF = LLONG_MAX;
  vector<ll> prv(n + 1, INF), cur(n + 1, INF);
  prv[0] = 0;                                  // zero trucks carry zero parcels
  for (int k = 1; k <= K; k++) {
    fill(cur.begin(), cur.end(), INF);
    for (int i = k; i <= n; i++)
      for (int j = k - 1; j < i; j++) {
        if (prv[j] == INF) continue;
        ll s = S[i] - S[j];
        if (s > U) continue;
        cur[i] = min(cur[i], prv[j] + (ll)(i - j) * s);
      }
    swap(prv, cur);
  }
  printf("%lld\n", prv[n] == INF ? -1LL : prv[n]);
}
