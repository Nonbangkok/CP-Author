// Naive version for lp_mo01_expiry_patrol: a restock just overwrites the
// slot, a patrol walks every slot from l to r and compares d_j with its own
// check day t + (j - l). O(N) per patrol, O(N * Q) in all, too slow for
// N, Q = 5 * 10^4 with long ranges.
#include <bits/stdc++.h>
using namespace std;

int d[50001];

int main() {
  int n, q;
  if (scanf("%d %d", &n, &q) != 2) return 0;
  for (int i = 1; i <= n; i++) scanf("%d", &d[i]);
  while (q--) {
    int type;
    scanf("%d", &type);
    if (type == 1) {
      int i, x;
      scanf("%d %d", &i, &x);
      d[i] = x;
    } else {
      int l, r, t;
      scanf("%d %d %d", &l, &r, &t);
      int c = 0;
      for (int j = l; j <= r; j++)
        if (d[j] < t + (j - l)) c++;  // checked on day t + (j - l)
      printf("%d\n", c);
    }
  }
}
