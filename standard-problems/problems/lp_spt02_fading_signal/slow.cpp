// Naive for lp_spt02_fading_signal: for each query, connect stations l, l+1,
// ... one at a time, updating the gcd, and stop at the first r whose gcd is
// <= k. O(N * Q): fine while N, Q <= 5,000, times out on the last subtask
// (its first case has N = Q = 10^5 and most queries run far or to the end).
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, q;
  cin >> n >> q;
  vector<int> a(n + 1);
  for (int i = 1; i <= n; i++) cin >> a[i];
  for (int j = 0; j < q; j++) {
    int l, lim;
    cin >> l >> lim;
    int g = 0, ans = -1;
    for (int r = l; r <= n; r++) {
      g = gcd(g, a[r]);
      if (g <= lim) {
        ans = r;
        break;
      }
    }
    cout << ans << '\n';
  }
}
