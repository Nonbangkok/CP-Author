// Reference for lp_ev01_face_up_runs: linearity of expectation on a circle.
// A group of face-up cards has exactly one first card i (up, card i - 1 down,
// indices around the circle), except when every card is up: then there is one
// group and no first card. So E = sum of u_i * (1 - u_{i-1}) + prod of u_i,
// with u_i = p_i / q_i mod 10^9 + 7. Every product keeps both factors < MOD.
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
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n;
  cin >> n;
  vector<long long> up(n);
  for (auto &u : up) {
    long long p, q;
    cin >> p >> q;
    u = p * power(q, MOD - 2) % MOD;
  }
  long long ans = 0, all = 1;
  for (int i = 0; i < n; i++) {
    long long down_before = (1 - up[(i + n - 1) % n] + MOD) % MOD;
    ans = (ans + up[i] * down_before) % MOD;
    all = all * up[i] % MOD;
  }
  cout << (ans + all) % MOD << '\n';
}
