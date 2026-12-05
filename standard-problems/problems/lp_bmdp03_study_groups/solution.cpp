// Reference for lp_bmdp03_study_groups: dp over subsets with submask
// enumeration. score[g] = sum of s[i][j] over pairs inside group g, built from
// g without its lowest member in O(2^N * N). dp[mask] = the best total for
// splitting exactly the students in mask. The group of mask's lowest student
// is low + some submask t of the rest; trying only groups that hold the
// lowest student lists every split once. Groups larger than G are skipped.
// sum over masks of 2^(popcount - 1) = (3^N - 1) / 2 steps, under 8 * 10^5
// for N = 13. |answer| <= 78 * 10^6; long long anyway.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, cap;
  cin >> n >> cap;
  vector<vector<long long>> s(n, vector<long long>(n));
  for (auto &row : s)
    for (auto &x : row) cin >> x;
  int full = (1 << n) - 1;
  vector<long long> score(1 << n, 0);
  for (int g = 1; g <= full; g++) {
    int low = __builtin_ctz(g);
    int rest = g & (g - 1);
    long long add = 0;
    for (int j = 0; j < n; j++)
      if (rest & (1 << j)) add += s[low][j];
    score[g] = score[rest] + add;
  }
  vector<long long> dp(1 << n, 0);
  for (int mask = 1; mask <= full; mask++) {
    int low = mask & -mask;
    int rest = mask ^ low;
    long long best = LLONG_MIN;
    for (int t = rest;; t = (t - 1) & rest) {
      int g = t | low;  // the group that holds mask's lowest student
      if (__builtin_popcount(g) <= cap) best = max(best, score[g] + dp[mask ^ g]);
      if (t == 0) break;
    }
    dp[mask] = best;  // t = 0 (alone) always fits, so best is set
  }
  cout << dp[full] << '\n';
}
