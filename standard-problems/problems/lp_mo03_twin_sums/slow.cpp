// Naive version for lp_mo03_twin_sums: every question is answered on its own
// in O(r - l + 1) with a count array (a hash map would do the same, only
// slower): walk the range left to right, each pack pairs with the packs of
// weight S - x seen before it. The counts are undone afterwards. O(N * Q) in
// the worst case, too slow for N, Q = 10^5 with long ranges.
#include <bits/stdc++.h>
using namespace std;

const int MAXA = 1000000;
int a[100001], cnt[MAXA + 1];

int main() {
  int n, q, s;
  if (scanf("%d %d %d", &n, &q, &s) != 3) return 0;
  for (int i = 1; i <= n; i++) scanf("%d", &a[i]);
  while (q--) {
    int l, r;
    scanf("%d %d", &l, &r);
    long long pairs = 0;
    for (int j = l; j <= r; j++) {
      int p = s - a[j];
      if (p >= 1 && p <= MAXA) pairs += cnt[p];
      cnt[a[j]]++;
    }
    for (int j = l; j <= r; j++) cnt[a[j]] = 0;
    printf("%lld\n", pairs);
  }
}
