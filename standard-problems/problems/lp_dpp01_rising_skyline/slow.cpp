// Naive: the O(N^2) DP from DP Basics. dp[i] = the longest strictly increasing
// run that ends at building i; try every earlier building j as the one before
// it. Fine for N <= 5,000, times out on the last subtask (N up to 2 * 10^5).
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n;
  cin >> n;
  vector<int> a(n);
  for (int &x : a) cin >> x;
  vector<int> dp(n, 1);
  int best = 0;
  for (int i = 0; i < n; i++) {
    for (int j = 0; j < i; j++)
      if (a[j] < a[i] && dp[j] + 1 > dp[i]) dp[i] = dp[j] + 1;
    best = max(best, dp[i]);
  }
  cout << best << '\n';
}
