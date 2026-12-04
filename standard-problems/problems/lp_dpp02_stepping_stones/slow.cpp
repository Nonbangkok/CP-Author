// Naive: the same ways[] DP, but every stone adds up the K previous ways
// values one by one, O(N * K). Fine for N, K <= 10^4, times out on the
// last subtask (N, K up to 10^6). A window has at most 10^6 terms below
// 10^9 + 7, so its sum (< 1.1 * 10^15) fits in long long before the one mod.
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1000000007;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, k;
  string s;
  cin >> n >> k >> s;
  vector<long long> ways(n + 1, 0);
  ways[0] = 1;
  for (int i = 1; i <= n; i++) {
    if (s[i] != '.') continue;
    long long sum = 0;
    for (int j = max(0, i - k); j < i; j++) sum += ways[j];
    ways[i] = sum % MOD;
  }
  cout << ways[n] << '\n';
}
