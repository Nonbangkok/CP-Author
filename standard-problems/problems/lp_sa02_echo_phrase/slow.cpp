// Slow version for lp_sa02_echo_phrase: O(N^2) time, O(N) memory, no
// suffix array. Rows of the all-pairs LCP table are built from the last
// start backwards: L[i][j] = (s[i] == s[j]) ? L[i+1][j+1] + 1 : 0.
// For start i, the substring of length len starting there occurs at
// cnt_i(len) = #{ j : L[i][j] >= len } starts (j = i included), which a
// histogram of row i plus suffix sums gives for every len at once.
// f(len) = max over i of cnt_i(len) is the largest number of occurrences of
// any substring of that length; it never grows with len, so
// ans[K] = the largest len with f(len) >= K, or 0.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n;
  string s;
  cin >> n >> s;
  vector<int> row(n + 1, 0), nxt(n + 1, 0), hist(n + 2, 0), f(n + 2, 0);
  for (int i = n - 1; i >= 0; i--) {
    fill(hist.begin(), hist.end(), 0);
    for (int j = 0; j < n; j++) {
      row[j] = (s[i] == s[j]) ? nxt[j + 1] + 1 : 0;
      hist[row[j]]++;
    }
    row[n] = 0;
    int atLeast = 0;
    for (int len = n; len >= 1; len--) {
      atLeast += hist[len];
      f[len] = max(f[len], atLeast);
    }
    swap(row, nxt);
  }
  vector<int> ans(n + 2, 0);
  for (int len = 1; len <= n; len++)
    if (f[len] >= 1) ans[f[len]] = max(ans[f[len]], len);
  for (int K = n - 1; K >= 1; K--) ans[K] = max(ans[K], ans[K + 1]);
  for (int K = 1; K <= n; K++) cout << ans[K] << (K < n ? ' ' : '\n');
}
