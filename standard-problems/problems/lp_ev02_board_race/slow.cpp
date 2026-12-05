// Naive for lp_ev02_board_race: the same a[i] + b[i] * x form as the reference
// (stay faces moved across, reset faces kept as x), but every square adds up its
// min(K, N - i) landing squares one by one and, on the squares with stay faces,
// finds its divisor's inverse by Fermat: O(N * min(N, K)). Fine while
// N * K <= 10^7, times out at N = 10^6, K = 5 * 10^5.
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
  int n, k, d;
  scanf("%d %d %d", &n, &k, &d);
  long long invK = power(k, MOD - 2);
  vector<long long> a(n + 1, 0), b(n + 1, 0);
  for (int i = n - 1; i >= 0; i--) {
    int m = min(k, n - i);
    int stay = 0, reset = 0;
    for (int over = 1; over <= k - m; over++) (over <= d ? stay : reset)++;
    long long sa = 0, sb = 0;
    for (int j = 1; j <= m; j++) {
      sa += a[i + j];
      sb += b[i + j];
      if (sa >= MOD) sa -= MOD;
      if (sb >= MOD) sb -= MOD;
    }
    long long inv = stay == 0 ? invK : power(k - stay, MOD - 2);
    a[i] = (k + sa) % MOD * inv % MOD;
    b[i] = (sb + reset) % MOD * inv % MOD;
  }
  printf("%lld\n", a[0] * power((1 - b[0] + MOD) % MOD, MOD - 2) % MOD);
}
