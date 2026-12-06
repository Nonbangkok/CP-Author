// Reference for lp_ter01_convoy_spread: binary search on the slope.
// Car i sits at x_i + v_i * t. The largest position is a max of lines (convex),
// the smallest a min of lines (concave), so the spread f(t) = max - min is
// convex in t, also on the integers: f(t + 1) - f(t) never decreases. The
// smallest t in [0, T] that minimises f is therefore the first t with
// t = T or f(t + 1) >= f(t), a F..F T..T predicate. About 31 steps of 2N work.
// Positions reach 10^9 + 10^4 * 10^9 and the spread 2 * 10^13: long long.
#include <bits/stdc++.h>
using namespace std;

int n;
long long T;
vector<long long> x, v;

long long spread(long long t) {
  long long hi = LLONG_MIN, lo = LLONG_MAX;
  for (int i = 0; i < n; i++) {
    long long p = x[i] + v[i] * t;
    hi = max(hi, p);
    lo = min(lo, p);
  }
  return hi - lo;
}

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  cin >> n >> T;
  x.resize(n);
  v.resize(n);
  for (int i = 0; i < n; i++) cin >> x[i] >> v[i];
  long long lo = -1, hi = T;  // ok(t) = (t == T or f(t + 1) >= f(t)); ok(T) is true
  while (hi - lo > 1) {
    long long mid = lo + (hi - lo) / 2;  // mid < T, so mid + 1 is still in range
    if (spread(mid + 1) >= spread(mid)) hi = mid;
    else lo = mid;
  }
  cout << spread(hi) << ' ' << hi << '\n';
}
