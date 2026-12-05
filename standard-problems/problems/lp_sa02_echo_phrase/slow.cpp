// Slow version for lp_sa02_echo_phrase: O(N^2) time, O(N) memory, no
// suffix array. Rows of the all-pairs LCP table are built from the last
// start backwards: L[i][j] = (s[i] == s[j]) ? L[i+1][j+1] + 1 : 0.
// Row i gives, for every length len, cnt_i(len) = #{ j : L[i][j] >= len }
// (j = i included) through a histogram and suffix sums, and
// prev = max over j < i of L[i][j]. The substring of length len starting at
// i is counted once, at its first occurrence (len > prev), in
// exact[cnt_i(len)]. ans[K] = exact[K] + ... + exact[n], in long long.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n;
  string s;
  cin >> n >> s;
  vector<int> row(n + 1, 0), nxt(n + 1, 0), hist(n + 2, 0);
  vector<long long> exact(n + 2, 0);
  for (int i = n - 1; i >= 0; i--) {
    fill(hist.begin(), hist.end(), 0);
    int prev = 0;
    for (int j = 0; j < n; j++) {
      row[j] = (s[i] == s[j]) ? nxt[j + 1] + 1 : 0;
      hist[row[j]]++;
      if (j < i) prev = max(prev, row[j]);
    }
    row[n] = 0;
    int atLeast = 0;
    for (int len = n; len >= 1; len--) {
      atLeast += hist[len];
      if (len > prev && len <= n - i) exact[atLeast]++;
    }
    swap(row, nxt);
  }
  for (int K = n - 1; K >= 1; K--) exact[K] += exact[K + 1];
  for (int K = 1; K <= n; K++) cout << exact[K] << (K < n ? ' ' : '\n');
}
