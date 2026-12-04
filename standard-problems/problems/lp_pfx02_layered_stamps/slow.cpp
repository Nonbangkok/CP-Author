// Naive O(K * NM): paint every cell of every stamp. Correct, and must time
// out on the last subtask.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, m, k, t;
  cin >> n >> m >> k >> t;
  vector<vector<int>> layers(n + 1, vector<int>(m + 1, 0));
  for (int s = 0; s < k; s++) {
    int r1, c1, r2, c2;
    cin >> r1 >> c1 >> r2 >> c2;
    for (int i = r1; i <= r2; i++)
      for (int j = c1; j <= c2; j++) layers[i][j]++;
  }
  int answer = 0;
  for (int i = 1; i <= n; i++)
    for (int j = 1; j <= m; j++)
      if (layers[i][j] == t) answer++;
  cout << answer << '\n';
}
