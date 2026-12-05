// Naive for lp_trie03_long_shift_xor: try every start l, extend r to the
// right keeping the running XOR, and count it once the shift is at least L
// long. O(N^2): fine for N <= 5,000, times out on the last subtask (its first
// case has N = 200,000).
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, L;
  cin >> n >> L;
  vector<int> a(n);
  for (auto& x : a) cin >> x;
  int ans = 0;
  for (int l = 0; l < n; l++) {
    int cur = 0;
    for (int r = l; r < n; r++) {
      cur ^= a[r];
      if (r - l + 1 >= L) ans = max(ans, cur);
    }
  }
  cout << ans << '\n';
}
