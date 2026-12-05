// Reference for lp_comb02_candy_shares: hand every kid L candies first, then the
// rest m = N - K * L are shared with no lower bound, which stars and bars counts
// as C(m + K - 1, K - 1). K * L can reach 10^12, so it is compared with N in
// 64-bit; when K * L > N there is no way (0). Tables fact / invfact go up to
// the largest m + K - 1 asked (< 2 * 10^6), O(1) per query.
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
  vector<array<long long, 3>> asks(q);
  long long top = 1;
  for (auto& [n, k, l] : asks) {
    cin >> n >> k >> l;
    if (k * l <= n) top = max(top, n - k * l + k - 1);
  }
  vector<long long> fact(top + 1), invfact(top + 1);
  fact[0] = 1;
  for (int i = 1; i <= top; i++) fact[i] = fact[i - 1] * i % MOD;
  invfact[top] = power(fact[top], MOD - 2);
  for (int i = top; i >= 1; i--) invfact[i - 1] = invfact[i] * i % MOD;
  for (auto [n, k, l] : asks) {
    if (k * l > n) {
      cout << 0 << '\n';
      continue;
    }
    long long m = n - k * l;  // candies left after everyone got L
    cout << fact[m + k - 1] * invfact[k - 1] % MOD * invfact[m] % MOD << '\n';
  }
}
