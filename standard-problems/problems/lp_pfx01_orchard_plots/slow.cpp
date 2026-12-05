// Naive O(Q * NM): add every plot of the block again for each query. Correct,
// and must time out on the last subtask.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, m, q;
  cin >> n >> m >> q;
  vector<vector<long long>> a(n + 1, vector<long long>(m + 1, 0));
  for (int i = 1; i <= n; i++)
    for (int j = 1; j <= m; j++) cin >> a[i][j];
  while (q--) {
    int r1, c1, r2, c2;
    cin >> r1 >> c1 >> r2 >> c2;
    long long sum = 0;
    for (int i = r1; i <= r2; i++)
      for (int j = c1; j <= c2; j++) sum += a[i][j];
    cout << sum << '\n';
  }
}
