// Reference for lp_comb01_team_picks: factorial and inverse-factorial tables up
// to the largest n asked, O(N) (one Fermat power for invfact[N], then
// invfact[i - 1] = invfact[i] * i going down), so each query is
// C(n, r) = n! / (r! (n - r)!) in O(1), and 0 when r > n.
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1000000007;

long long power(long long a, long long b) {
  long long result = 1;
  a %= MOD;
  while (b > 0) {
    if (b & 1) result = result * a % MOD;
    a = a * a % MOD;
    b >>= 1;
  }
  return result;
}

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int q;
  cin >> q;
  vector<pair<int, int>> asks(q);
  int top = 1;
  for (auto& [n, r] : asks) {
    cin >> n >> r;
    top = max(top, n);
  }
  vector<long long> fact(top + 1), invfact(top + 1);
  fact[0] = 1;
  for (int i = 1; i <= top; i++) fact[i] = fact[i - 1] * i % MOD;
  invfact[top] = power(fact[top], MOD - 2);
  for (int i = top; i >= 1; i--) invfact[i - 1] = invfact[i] * i % MOD;
  for (auto [n, r] : asks) {
    if (r > n) {
      cout << 0 << '\n';
      continue;
    }
    cout << fact[n] * invfact[r] % MOD * invfact[n - r] % MOD << '\n';
  }
}
