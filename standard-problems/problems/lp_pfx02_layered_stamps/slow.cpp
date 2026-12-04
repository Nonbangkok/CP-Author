// Naive O((K + Q) * NM): paint every pixel of every stamp, then add up every
// pixel of every question. Correct, and must time out on the last subtask.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, m, k, q;
  cin >> n >> m >> k >> q;
  vector<vector<long long>> g(n + 1, vector<long long>(m + 1, 0));
  for (int s = 0; s < k; s++) {
    int r1, c1, r2, c2;
    long long w;
    cin >> r1 >> c1 >> r2 >> c2 >> w;
    for (int i = r1; i <= r2; i++)
      for (int j = c1; j <= c2; j++) g[i][j] += w;
  }
  while (q--) {
    int r1, c1, r2, c2;
    cin >> r1 >> c1 >> r2 >> c2;
    long long sum = 0;
    for (int i = r1; i <= r2; i++)
      for (int j = c1; j <= c2; j++) sum += g[i][j];
    cout << sum << '\n';
  }
}
