// Reference for lp_dpp02_stepping_stones: ways[i] = number of hop sequences
// from stone 0 to stone i (0 on a cracked stone), the sum of ways[i-K..i-1].
// That window is a range sum, so keep pre[i] = ways[0] + ... + ways[i-1]
// (mod 10^9 + 7) while filling: ways[i] = pre[i] - pre[max(0, i - K)].
// O(N), no recursion.
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1000000007;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, k;
  string s;
  cin >> n >> k >> s;
  vector<long long> ways(n + 1, 0), pre(n + 2, 0);
  ways[0] = 1;
  pre[1] = 1;
  for (int i = 1; i <= n; i++) {
    if (s[i] == '.') ways[i] = (pre[i] - pre[max(0, i - k)] + MOD) % MOD;
    pre[i + 1] = (pre[i] + ways[i]) % MOD;
  }
  cout << ways[n] << '\n';
}
