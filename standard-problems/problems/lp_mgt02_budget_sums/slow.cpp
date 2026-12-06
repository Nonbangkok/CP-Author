// Naive for lp_mgt02_budget_sums: decode each query, then add min(a_i, x)
// over every office of [l, r]. O(N * Q): fine while N, Q <= 5,000, times out
// on the last subtask (its first case has N = Q = 10^5 and long ranges).
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, q;
  cin >> n >> q;
  vector<long long> a(n + 1);
  for (int i = 1; i <= n; i++) cin >> a[i];
  long long key = 0;
  for (int j = 0; j < q; j++) {
    long long l, r, x;
    cin >> l >> r >> x;
    l ^= key;
    r ^= key;
    x ^= key;
    long long total = 0;
    for (long long i = l; i <= r; i++) total += min(a[i], x);
    cout << total << '\n';
    key = total % 1000000;
  }
}
