// Naive reference for lp_cht02_taxi_fares: keep the active companies on a
// stack (cancel pops the newest), and answer each ask by scanning all of
// them. O(Q) per ask: fine for Q <= 5,000, times out on the full cases.
#include <bits/stdc++.h>
using namespace std;

typedef long long ll;

struct Company {
  ll a, b;
  int lo, hi;
};

int main() {
  int q;
  if (scanf("%d", &q) != 1) return 0;
  vector<Company> st;
  for (int i = 0; i < q; i++) {
    int t;
    scanf("%d", &t);
    if (t == 1) {
      Company c;
      scanf("%lld %lld %d %d", &c.a, &c.b, &c.lo, &c.hi);
      st.push_back(c);
    } else if (t == 2) {
      int d;
      scanf("%d", &d);
      ll best = -1;
      for (const Company& c : st)
        if (c.lo <= d && d <= c.hi) {
          ll f = c.a + c.b * d;
          if (best == -1 || f < best) best = f;
        }
      printf("%lld\n", best);
    } else {
      st.pop_back();
    }
  }
}
