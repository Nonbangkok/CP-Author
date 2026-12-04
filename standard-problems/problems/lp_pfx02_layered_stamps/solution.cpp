// Reference for lp_pfx02_layered_stamps: 2D difference array. Each stamp
// touches four corners of d, then a 2D prefix sum turns d into the layer count
// of every cell, O(K + NM). Row N + 1 and column M + 1 catch the corners that
// fall just outside the sheet.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, m, k, t;
  cin >> n >> m >> k >> t;
  vector<vector<int>> d(n + 2, vector<int>(m + 2, 0));
  for (int s = 0; s < k; s++) {
    int r1, c1, r2, c2;
    cin >> r1 >> c1 >> r2 >> c2;
    d[r1][c1]++;
    d[r1][c2 + 1]--;
    d[r2 + 1][c1]--;
    d[r2 + 1][c2 + 1]++;
  }
  int answer = 0;
  for (int i = 1; i <= n; i++)
    for (int j = 1; j <= m; j++) {
      d[i][j] += d[i - 1][j] + d[i][j - 1] - d[i - 1][j - 1];
      if (d[i][j] == t) answer++;
    }
  cout << answer << '\n';
}
