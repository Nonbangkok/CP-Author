// Reference for lp_idp02_palindrome_cuts. pal[l][r] (is s[l..r] a
// palindrome?) is an interval DP filled by length: s[l] == s[r] and the
// inside s[l+1..r-1] is a palindrome (lengths 1 and 2 need only the first
// test). Then best[i] = the fewest pieces for the first i letters = min over
// j < i with pal[j][i-1] of best[j] + 1. O(N^2) time, N^2 bytes of memory
// (9 MB for N = 3000).
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n;
  string s;
  cin >> n >> s;
  vector<vector<char>> pal(n, vector<char>(n, 0));
  for (int len = 1; len <= n; len++)
    for (int l = 0; l + len - 1 < n; l++) {
      int r = l + len - 1;
      pal[l][r] = s[l] == s[r] && (len <= 2 || pal[l + 1][r - 1]);
    }
  vector<int> best(n + 1, INT_MAX);
  best[0] = 0;
  for (int i = 1; i <= n; i++)
    for (int j = 0; j < i; j++)
      if (pal[j][i - 1]) best[i] = min(best[i], best[j] + 1);
  cout << best[n] << '\n';
}
