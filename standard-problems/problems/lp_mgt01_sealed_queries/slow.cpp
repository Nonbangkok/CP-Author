// Naive for lp_mgt01_sealed_queries: decode each query, then scan every item
// of [l, r]. O(N * Q): fine while N, Q <= 5,000, times out on the last
// subtask (its first case has N = Q = 10^5 and long ranges).
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, q;
  cin >> n >> q;
  vector<int> a(n + 1);
  for (int i = 1; i <= n; i++) cin >> a[i];
  int last = 0;
  for (int j = 0; j < q; j++) {
    int l, r, x;
    cin >> l >> r >> x;
    l ^= last;
    r ^= last;
    x ^= last;
    int cnt = 0, best = -1;
    for (int i = l; i <= r; i++)
      if (a[i] <= x) {
        cnt++;
        best = max(best, a[i]);
      }
    cout << cnt << ' ' << best << '\n';
    last = cnt;
  }
}
