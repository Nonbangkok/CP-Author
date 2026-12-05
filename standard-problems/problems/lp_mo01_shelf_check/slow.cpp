// Naive version for lp_mo01_shelf_check: a replacement just overwrites the
// slot, a check walks every slot from l to r. O(N) per check, O(N * Q) in all,
// too slow for N, Q = 5 * 10^4 with long ranges.
#include <bits/stdc++.h>
using namespace std;

int a[50001];

int main() {
  int n, q;
  if (scanf("%d %d", &n, &q) != 2) return 0;
  for (int i = 1; i <= n; i++) scanf("%d", &a[i]);
  while (q--) {
    int type;
    scanf("%d", &type);
    if (type == 1) {
      int i, x;
      scanf("%d %d", &i, &x);
      a[i] = x;
    } else {
      int l, r, k;
      scanf("%d %d %d", &l, &r, &k);
      int c = 0;
      for (int j = l; j <= r; j++)
        if (a[j] <= k) c++;
      printf("%d\n", c);
    }
  }
}
