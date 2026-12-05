// Reference for lp_dcdp02_sewing_strips: interval dp with Knuth's
// optimisation, O(N^2).
//   dp[l][r] = min over l <= k < r of dp[l][k] + dp[k+1][r]  +  w(l, r)
//   w(l, r)  = (r - l + 1) * (S[r] - S[l-1])       (the last seam of l..r)
// w satisfies the quadrangle inequality (split [a, d] at a <= b <= c <= d
// into X = [a, b), Y = [b, c], Z = (c, d]: w(a,d) + w(b,c) - w(a,c) - w(b,d)
// = |X| * sum(Z) + |Z| * sum(X) >= 0) and grows with the interval (a >= 1),
// so the smallest best split satisfies opt[l][r-1] <= opt[l][r] <= opt[l+1][r].
// Summed over one diagonal r - l = d the windows telescope to O(N), so
// all intervals together cost O(N^2).
// Memory: dp is (N+1)^2 long long = 72 MB at N = 3,000; opt fits in a short
// (values <= 3,000), another 18 MB.
// Bounds: a balanced plan costs at most (log2 N + 1) * N * total <= 13 * 3e3
// * 3e9 < 1.2e14, so every dp value and every candidate sum fits long long.
#include <bits/stdc++.h>
using namespace std;

typedef long long ll;

int main() {
  int n;
  if (scanf("%d", &n) != 1) return 0;
  vector<ll> S(n + 1, 0);
  for (int i = 1; i <= n; i++) {
    ll a;
    scanf("%lld", &a);
    S[i] = S[i - 1] + a;
  }
  // flat tables, row l holds dp[l][*]; raw pointers keep the -O0 inner loop lean
  const size_t W = n + 2;
  vector<ll> dpv(W * W, 0);
  vector<short> optv(W * W, 0);
  ll* dp = dpv.data();
  short* opt = optv.data();
  // l goes down, r goes up: dp[l][k] (k < r) is already in row l and
  // dp[k+1][r], opt[l+1][r] sit in rows below l, all finished
  for (int l = n; l >= 1; l--) {
    opt[l * W + l] = (short)l;
    for (int r = l + 1; r <= n; r++) {
      int lo = opt[l * W + r - 1], hi = opt[(l + 1) * W + r];
      if (hi > r - 1) hi = r - 1;
      ll best = LLONG_MAX;
      int bk = lo;
      for (int k = lo; k <= hi; k++) {
        ll v = dp[l * W + k] + dp[(k + 1) * W + r];
        if (v < best) { best = v; bk = k; }
      }
      dp[l * W + r] = best + (ll)(r - l + 1) * (S[r] - S[l - 1]);
      opt[l * W + r] = (short)bk;
    }
  }
  printf("%lld\n", dp[1 * W + n]);
}
