// Reference for lp_pfx02_layered_stamps: every stamp touches four corners of a
// 2D difference array; one 2D prefix sum turns it into the final brightness,
// a second one into rectangle totals, so each question is four lookups.
// O(K + NM + Q). Totals reach N*M*K*10^4 = 5 * 10^14: long long.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, m, k, q;
  cin >> n >> m >> k >> q;
  vector<vector<long long>> g(n + 2, vector<long long>(m + 2, 0));
  for (int s = 0; s < k; s++) {
    int r1, c1, r2, c2;
    long long w;
    cin >> r1 >> c1 >> r2 >> c2 >> w;
    g[r1][c1] += w;
    g[r1][c2 + 1] -= w;
    g[r2 + 1][c1] -= w;
    g[r2 + 1][c2 + 1] += w;
  }
  for (int pass = 0; pass < 2; pass++)  // 1st: brightness of each pixel, 2nd: totals from (1, 1)
    for (int i = 1; i <= n; i++)
      for (int j = 1; j <= m; j++) g[i][j] += g[i - 1][j] + g[i][j - 1] - g[i - 1][j - 1];
  while (q--) {
    int r1, c1, r2, c2;
    cin >> r1 >> c1 >> r2 >> c2;
    cout << g[r2][c2] - g[r1 - 1][c2] - g[r2][c1 - 1] + g[r1 - 1][c1 - 1] << '\n';
  }
}
