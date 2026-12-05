// Reference for lp_ter02_rain_level: binary search on a real number.
// With the water at level L, trench i holds w_i * (L - h_i)^2 when L > h_i and
// nothing otherwise, so the total water(L) only grows with L and the level is
// the L with water(L) = V. Start with water(0) = 0 < V (every h_i >= 0) and
// water(2e9) >= (2e9 - h_min)^2 >= 10^18 >= V, then halve the range a fixed
// 100 times: no "hi - lo > eps" test, which never ends once L is near 10^9
// (neighbouring doubles there are about 1.2e-7 apart). The statement promises
// the exact level is at least 1e-6 away from a rounding boundary, so "%.3f"
// prints the one correct string. O(100 N).
#include <bits/stdc++.h>
using namespace std;

int n;
vector<double> h, w;

double water(double level) {
  double total = 0;
  for (int i = 0; i < n; i++) {
    if (level > h[i]) {
      double d = level - h[i];
      total += w[i] * d * d;
    }
  }
  return total;
}

int main() {
  long long volume;
  if (scanf("%d %lld", &n, &volume) != 2) return 0;
  h.resize(n);
  w.resize(n);
  for (int i = 0; i < n; i++) scanf("%lf %lf", &h[i], &w[i]);
  double lo = 0, hi = 2e9;  // water(lo) < V, water(hi) >= V
  for (int it = 0; it < 100; it++) {
    double mid = (lo + hi) / 2;
    if (water(mid) >= (double)volume) hi = mid;
    else lo = mid;
  }
  printf("%.3f\n", hi);
}
