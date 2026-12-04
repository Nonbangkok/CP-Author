// Naive: the same two rolling rows, but each total s tries every face 1..F_i
// of the new die and adds cur[s - face] one by one, O(N * S * F). Fine for
// N, S <= 600 with F_i <= 200 (and for N, S <= 100), times out on the last
// subtask (N, S, F up to 3,000). Each sum has at most 3,000 terms below
// 10^9 + 7, so it fits in long long before the mod.
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1000000007;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, total;
  cin >> n >> total;
  vector<long long> cur(total + 1, 0), nxt(total + 1, 0);
  cur[0] = 1;
  for (int i = 0; i < n; i++) {
    int f;
    cin >> f;
    for (int s = 0; s <= total; s++) {
      long long sum = 0;
      for (int face = 1; face <= f; face++)
        if (face <= s) sum += cur[s - face];
      nxt[s] = sum % MOD;
    }
    swap(cur, nxt);
  }
  cout << cur[total] << '\n';
}
