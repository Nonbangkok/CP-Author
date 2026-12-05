// Naive O(N * T): try every minute 0..T and keep the first one with the
// smallest spread. Correct, and must time out on the last subtask.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n;
  long long T;
  cin >> n >> T;
  vector<long long> x(n), v(n);
  for (int i = 0; i < n; i++) cin >> x[i] >> v[i];
  long long best = LLONG_MAX, bestT = 0;
  for (long long t = 0; t <= T; t++) {
    long long hi = LLONG_MIN, lo = LLONG_MAX;
    for (int i = 0; i < n; i++) {
      long long p = x[i] + v[i] * t;
      if (p > hi) hi = p;
      if (p < lo) lo = p;
    }
    if (hi - lo < best) {
      best = hi - lo;
      bestT = t;
    }
  }
  cout << best << ' ' << bestT << '\n';
}
