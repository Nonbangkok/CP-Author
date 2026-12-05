// Naive for lp_spt01_peak_finder: scan every post of [l, r] for each query,
// keeping the first strict maximum. O(N * Q): fine while N, Q <= 5,000, times
// out on the last subtask (its first case has N = 2*10^5, Q = 10^5 and long
// ranges).
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, q;
  cin >> n >> q;
  vector<int> h(n + 1);
  for (int i = 1; i <= n; i++) cin >> h[i];
  for (int j = 0; j < q; j++) {
    int l, r;
    cin >> l >> r;
    int p = l;
    for (int i = l + 1; i <= r; i++)
      if (h[i] > h[p]) p = i;
    cout << h[p] << ' ' << p << '\n';
  }
}
