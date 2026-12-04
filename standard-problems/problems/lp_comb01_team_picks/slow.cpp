// Naive: every query on its own. Multiply n (n - 1) ... (n - k + 1) and k! with
// k = min(r, n - r), then divide by k! with one Fermat inverse. O(k + log p)
// per query: correct, and must time out on the last subtask.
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
  while (q--) {
    long long n, r;
    cin >> n >> r;
    if (r > n) {
      cout << 0 << '\n';
      continue;
    }
    long long k = min(r, n - r);
    long long num = 1, den = 1;
    for (long long i = 0; i < k; i++) {
      num = num * (n - i) % MOD;
      den = den * (i + 1) % MOD;
    }
    cout << num * power(den, MOD - 2) % MOD << '\n';
  }
}
