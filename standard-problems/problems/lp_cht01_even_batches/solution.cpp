// Reference for lp_cht01_even_batches: dp over the prefix sums S with a
// monotone convex hull trick.
//   dp[i] = min over j <= i - L (j = 0 or j >= L) of
//           dp[j] + (S[i] - S[j] - T)^2 + C.
// With x = S[i] - T the term is (x - S[j])^2 = x^2 - 2 S[j] x + S[j]^2, so
// every finished j is the line  m = -2 S[j],  b = dp[j] + S[j]^2  and
// dp[i] = x^2 + C + min_j (m_j x + b_j).
// A batch holds at least L parcels, so line j may only be used once
// i >= j + L: it is added exactly when i reaches j + L (late insertion).
// a >= 0 makes S non-decreasing: slopes arrive non-increasing (equal when
// a parcel weighs 0) and x is non-decreasing, so a deque with a moving front
// is enough, O(N) in all.
// Bounds (a <= 1000, N <= 2e5, T, C <= 1e9): S <= 2e8, |x| <= 1e9,
// dp <= (S - T)^2 + C <= 1e18 + 1e9, so every value m x + b + x^2 stays
// below 2.5e18 in long long. Only the hull test multiplies a b difference
// (~1e18) by a slope difference (~4e8), so that product is __int128.
#include <bits/stdc++.h>
using namespace std;

typedef long long ll;

struct Line {
  ll m, b;
  ll at(ll x) const { return m * x + b; }
};

// l2 is never the minimum once l3 is in (slopes m1 > m2 > m3)
bool useless(const Line& l1, const Line& l2, const Line& l3) {
  return (__int128)(l3.b - l1.b) * (l1.m - l2.m) <= (__int128)(l2.b - l1.b) * (l1.m - l3.m);
}

int main() {
  int n, L;
  ll T, C;
  if (scanf("%d %d %lld %lld", &n, &L, &T, &C) != 4) return 0;
  vector<ll> S(n + 1, 0);
  for (int i = 1; i <= n; i++) {
    ll a;
    scanf("%lld", &a);
    S[i] = S[i - 1] + a;
  }
  vector<ll> dp(n + 1, 0);
  vector<Line> hull;
  size_t head = 0;
  auto add = [&](Line nl) {
    if (hull.size() > head && hull.back().m == nl.m) {  // same slope: keep the lower one
      if (hull.back().b <= nl.b) return;
      hull.pop_back();
    }
    while (hull.size() >= head + 2 && useless(hull[hull.size() - 2], hull.back(), nl)) hull.pop_back();
    hull.push_back(nl);
  };
  for (int i = L; i <= n; i++) {
    int j = i - L;                             // batch j+1..i has exactly L parcels
    if (j == 0 || j >= L) add({-2 * S[j], dp[j] + S[j] * S[j]});
    ll x = S[i] - T;
    while (hull.size() >= head + 2 && hull[head + 1].at(x) <= hull[head].at(x)) head++;
    dp[i] = hull[head].at(x) + x * x + C;
  }
  printf("%lld\n", dp[n]);
}
