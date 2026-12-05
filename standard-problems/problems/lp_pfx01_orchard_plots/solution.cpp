// Reference for lp_pfx01_orchard_plots: 2D prefix sums,
// P[i][j] = sum of the rectangle (1, 1)..(i, j); each query is four lookups,
// O(NM + Q). Sums reach 9 * 10^13, so P is long long.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, m, q;
  cin >> n >> m >> q;
  vector<vector<long long>> p(n + 1, vector<long long>(m + 1, 0));
  for (int i = 1; i <= n; i++)
    for (int j = 1; j <= m; j++) {
      long long x;
      cin >> x;
      p[i][j] = x + p[i - 1][j] + p[i][j - 1] - p[i - 1][j - 1];
    }
  while (q--) {
    int r1, c1, r2, c2;
    cin >> r1 >> c1 >> r2 >> c2;
    cout << p[r2][c2] - p[r1 - 1][c2] - p[r2][c1 - 1] + p[r1 - 1][c1 - 1] << '\n';
  }
}
