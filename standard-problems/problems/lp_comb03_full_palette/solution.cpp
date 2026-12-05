// Reference for lp_comb03_full_palette: inclusion-exclusion over the team
// colours that are missing. Paintings that avoid a chosen set of j team colours
// may use the other K - j team colours and all W extra colours: (K + W - j)^N.
// So the paintings that use every team colour number
//   sum_{j=0}^{K} (-1)^j C(K, j) (K + W - j)^N   (mod p),
// with C(K, j) from fact / invfact tables and each power by fast exponentiation:
// O(K log N). The answer is 0 when K > N (the sum gives that by itself). Every
// subtraction is normalised with + MOD.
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
  long long n;
  int k, w;
  cin >> n >> k >> w;
  vector<long long> fact(k + 1), invfact(k + 1);
  fact[0] = 1;
  for (int i = 1; i <= k; i++) fact[i] = fact[i - 1] * i % MOD;
  invfact[k] = power(fact[k], MOD - 2);
  for (int i = k; i >= 1; i--) invfact[i - 1] = invfact[i] * i % MOD;
  long long answer = 0;
  for (int j = 0; j <= k; j++) {
    long long ways = fact[k] * invfact[j] % MOD * invfact[k - j] % MOD;  // C(K, j)
    long long term = ways * power(k + w - j, n) % MOD;
    if (j % 2 == 0) answer = (answer + term) % MOD;
    else answer = (answer - term + MOD) % MOD;
  }
  cout << answer << '\n';
}
