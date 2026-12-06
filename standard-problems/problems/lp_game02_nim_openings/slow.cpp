// Naive for lp_game02_nim_openings: after every update, XOR all piles again
// and test every pile (a_i ^ X < a_i). O(N) per answer, O(N * Q) in all:
// fine for N, Q <= 5,000, times out at N = Q = 10^5.
#include <bits/stdc++.h>
using namespace std;

int main() {
  int n, q;
  scanf("%d %d", &n, &q);
  vector<int> a(n + 1);
  for (int i = 1; i <= n; i++) scanf("%d", &a[i]);
  for (int t = 0; t <= q; t++) {
    if (t > 0) {
      int i, v;
      scanf("%d %d", &i, &v);
      a[i] = v;
    }
    int x = 0;
    for (int i = 1; i <= n; i++) x ^= a[i];
    int ways = 0;
    for (int i = 1; i <= n; i++)
      if ((a[i] ^ x) < a[i]) ways++;
    printf("%d\n", ways);
  }
}
