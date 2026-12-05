// Reference for lp_ev02_board_race: expectation DP backwards from the goal, with
// a self-loop on every square and one unknown. Let x = E[0]. From square i,
// m_i = min(K, N - i) faces land on i + 1 .. i + m_i, s_i = min(D, K - m_i)
// faces overshoot by at most D (stay on i) and t_i = K - m_i - s_i faces go
// back to square 0. So
//   E[i] = 1 + (1/K) * (E[i+1] + ... + E[i+m_i] + s_i * E[i] + t_i * x),
// and moving s_i * E[i] across gives
//   E[i] = (K + E[i+1] + ... + E[i+m_i] + t_i * x) / (K - s_i).
// Keep every E[i] as a[i] + b[i] * x; the window sums of a and b slide as i goes
// down, and the inverses of 1..K come from one linear table, so all of it is
// O(N + K). At square 0, x = a[0] + b[0] * x gives x = a[0] / (1 - b[0]).
// Every product keeps both factors < MOD.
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
  vector<long long> inv(k + 1, 1);  // inv[v] = v^{-1} mod p
  for (int v = 2; v <= k; v++) inv[v] = (MOD - MOD / v) * inv[MOD % v] % MOD;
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
    int s = min(d, k - m);
    int t = k - m - s;
    a[i] = (k + sa) % MOD * inv[k - s] % MOD;
    b[i] = (sb + t) % MOD * inv[k - s] % MOD;
  }
  long long x = a[0] * power((1 - b[0] + MOD) % MOD, MOD - 2) % MOD;
  printf("%lld\n", x);
}
