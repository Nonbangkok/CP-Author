// Naive for lp_pst02_kth_lantern: decode each query, copy the brightness of
// both stretches into one list (a lantern in both is copied twice), then let
// nth_element put the k-th smallest in place. O(length) per query, so
// O(N * Q) in all: fine while N, Q <= 5,000, times out on the last subtask
// (its first case has N = 10^5, Q = 5 * 10^4 and long stretches).
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, q;
  cin >> n >> q;
  vector<int> a(n + 1);
  for (int i = 1; i <= n; i++) cin >> a[i];
  long long z = 0;
  vector<int> notes;
  for (int j = 0; j < q; j++) {
    long long l1, r1, l2, r2, k;
    cin >> l1 >> r1 >> l2 >> r2 >> k;
    l1 ^= z, r1 ^= z, l2 ^= z, r2 ^= z, k ^= z;
    notes.assign(a.begin() + l1, a.begin() + r1 + 1);
    notes.insert(notes.end(), a.begin() + l2, a.begin() + r2 + 1);
    nth_element(notes.begin(), notes.begin() + (k - 1), notes.end());
    int ans = notes[k - 1];
    cout << ans << '\n';
    z = ans % 1000000;
  }
}
