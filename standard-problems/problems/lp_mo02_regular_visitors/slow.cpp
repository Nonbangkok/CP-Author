// Naive version for lp_mo02_regular_visitors: count every range from scratch,
// O(r - l + 1) per question, then undo the counts. O(N * Q) in the worst
// case, too slow for N, Q = 10^5 with long ranges.
#include <bits/stdc++.h>
using namespace std;

int a[100001], cnt[100001];

int main() {
  int n, q, k;
  if (scanf("%d %d %d", &n, &q, &k) != 3) return 0;
  for (int i = 1; i <= n; i++) scanf("%d", &a[i]);
  while (q--) {
    int l, r;
    scanf("%d %d", &l, &r);
    int c = 0;
    for (int j = l; j <= r; j++)
      if (++cnt[a[j]] == k) c++;
    for (int j = l; j <= r; j++) cnt[a[j]] = 0;
    printf("%d\n", c);
  }
}
