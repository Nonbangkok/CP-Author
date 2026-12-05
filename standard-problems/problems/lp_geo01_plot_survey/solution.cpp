// Reference for lp_geo01_plot_survey: the shoelace formula on the cross product.
// Twice the signed area of a plot = sum over its edges of cross(p[i], p[i+1])
// (the origin as the fixed point). Positive means the corners were listed
// counter-clockwise, negative clockwise; a simple polygon never gives 0.
// Bound: |x|, |y| <= 10^6, so one term is at most 2 * 10^12 in absolute value
// and a plot has at most 2 * 10^5 corners: every partial sum stays below
// 4 * 10^17, far inside long long.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int plots;
  cin >> plots;
  vector<long long> x, y;
  while (plots--) {
    int n;
    cin >> n;
    x.assign(n, 0);
    y.assign(n, 0);
    for (int i = 0; i < n; i++) cin >> x[i] >> y[i];
    long long s = 0;
    for (int i = 0; i < n; i++) {
      int j = (i + 1 == n) ? 0 : i + 1;
      s += x[i] * y[j] - x[j] * y[i];
    }
    cout << (s < 0 ? -s : s) << (s > 0 ? " CCW" : " CW") << '\n';
  }
}
