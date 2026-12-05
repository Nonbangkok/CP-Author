// Reference for lp_ev02_board_race: expectation DP backwards from the goal, with
// one unknown. Let x = E[0]. A roll from square i lands on i + j (j <= m_i =
// min(K, N - i)) or goes back to square 0, so
//   E[i] = 1 + (1/K) * (E[i+1] + ... + E[i+m_i]) + ((K - m_i)/K) * x.
// Keep every E[i] as a[i] + b[i] * x; the window sums of a and b slide as i goes
// down, so all of it is O(N). At square 0, x = a[0] + b[0] * x gives
// x = a[0] / (1 - b[0]). Every product keeps both factors < MOD.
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
  vector<long long> a(n + 1, 0), b(n + 1, 0);  // a[n] = b[n] = 0
  long long sa = 0, sb = 0;  // sums of a, b over squares i+1 .. min(i+k, n)
  for (int i = n - 1; i >= 0; i--) {
    sa = (sa + a[i + 1]) % MOD;
    sb = (sb + b[i + 1]) % MOD;
    if (i + k + 1 <= n) {
      sa = (sa - a[i + k + 1] + MOD) % MOD;
      sb = (sb - b[i + k + 1] + MOD) % MOD;
    }
    int m = min(k, n - i);
    a[i] = (1 + sa * invK) % MOD;
    b[i] = (sb + (k - m)) % MOD * invK % MOD;
  }
  long long x = a[0] * power((1 - b[0] + MOD) % MOD, MOD - 2) % MOD;
  printf("%lld\n", x);
}
