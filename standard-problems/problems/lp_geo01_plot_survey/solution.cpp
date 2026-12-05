// Reference for lp_geo01_plot_survey: the shoelace formula on the cross product,
// then one orientation per corner.
// Twice the signed area of a plot = sum over its edges of cross(p[i], p[i+1])
// (the origin as the fixed point). Positive means the corners were listed
// counter-clockwise, negative clockwise; a simple polygon never gives 0.
// A corner is reflex when its turn cross(p[i] - p[i-1], p[i+1] - p[i]) is
// nonzero and has the opposite sign of the area; a turn of 0 (the corner lies
// on the straight line through its neighbours, a 180 degree corner) is not.
// Bounds: |x|, |y| <= 10^6, so one shoelace term is at most 2 * 10^12 in
// absolute value and a plot has at most 2 * 10^5 corners: every partial sum
// stays below 4 * 10^17. A turn multiplies two differences of at most 2 * 10^6,
// so it is at most 8 * 10^12. Both far inside long long.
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
    int reflex = 0;
    for (int i = 0; i < n; i++) {
      int a = (i == 0) ? n - 1 : i - 1, c = (i + 1 == n) ? 0 : i + 1;
      long long turn = (x[i] - x[a]) * (y[c] - y[i]) - (y[i] - y[a]) * (x[c] - x[i]);
      if ((turn > 0 && s < 0) || (turn < 0 && s > 0)) reflex++;
    }
    cout << (s < 0 ? -s : s) << (s > 0 ? " CCW " : " CW ") << reflex << '\n';
  }
}
