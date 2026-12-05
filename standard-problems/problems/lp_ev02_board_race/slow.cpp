// Naive for lp_ev02_board_race: the same a[i] + b[i] * x form as the reference,
// but every square adds up its min(K, N - i) landing squares one by one:
// O(N * min(N, K)). Fine while N * K <= 10^7, times out at N = 10^6, K = 5 * 10^5.
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1'000'000'007;

long long power(long long b, long long e) {
  long long r = 1;
  b %= MOD;
  while (e > 0) {
    if (e & 1) r = r * b % MOD;
    b = b * b % MOD;
    e >>= 1;
  }
  return r;
}

int main() {
  int n, k;
  scanf("%d %d", &n, &k);
  long long invK = power(k, MOD - 2);
  vector<long long> a(n + 1, 0), b(n + 1, 0);
  for (int i = n - 1; i >= 0; i--) {
    int m = min(k, n - i);
    long long sa = 0, sb = 0;
    for (int j = 1; j <= m; j++) {
      sa += a[i + j];
      sb += b[i + j];
      if (sa >= MOD) sa -= MOD;
      if (sb >= MOD) sb -= MOD;
    }
    a[i] = (1 + sa * invK) % MOD;
    b[i] = (sb + (k - m)) % MOD * invK % MOD;
  }
  printf("%lld\n", a[0] * power((1 - b[0] + MOD) % MOD, MOD - 2) % MOD);
}
