// Reference for lp_dcdp01_truck_loading: K-layer partition dp with the
// divide & conquer optimisation, O(K * N log N).
//   w(l, r) = (r - l + 1) * (S[r] - S[l-1])   if S[r] - S[l-1] <= U, else INF
//   f_1[i]  = w(1, i)
//   f_k[i]  = min over j in [k-1, i-1] of f_{k-1}[j] + w(j+1, i)
// len * sum satisfies the quadrangle inequality: splitting [a, d] at
// a <= b <= c <= d into X = [a, b), Y = [b, c], Z = (c, d] gives
// w(a,d) + w(b,c) - w(a,c) - w(b,d) = |X| * sum(Z) + |Z| * sum(X) >= 0.
// INF keeps it: if w(a, d) is finite so are all its sub-intervals.
// opt(i) = the LARGEST j reaching the minimum, ties among INF included
// (scan j upwards and take c <= best). On a row that is all INF this is the
// right end of the search range, so rows to its left keep their full range.
// Every a_i <= U makes the finite window of row i an interval
// [max(L(i), k-1), min(R, i-1)] whose both ends never move left as i grows,
// so the largest argmin is non-decreasing over the feasible rows and the
// infeasible rows only form a suffix. Recursion depth is log2 N (about 17).
// Bounds: sum <= 1e5 * 1e4 = 1e9, a truck costs <= 1e5 * 1e9 = 1e14 and the
// total is <= N * total sum <= 1e14, all in long long.
#include <bits/stdc++.h>
using namespace std;

typedef long long ll;
const ll INF = LLONG_MAX;

int n, K;
ll U;
vector<ll> S, prv, cur;
int layer;

ll w(int l, int r) {                     // truck holding parcels l..r
  ll s = S[r] - S[l - 1];
  if (s > U) return INF;
  return (ll)(r - l + 1) * s;
}

void solve(int lo, int hi, int optL, int optR) {
  if (lo > hi) return;
  int mid = (lo + hi) / 2;
  ll best = INF;
  int bestj = -1;
  int jhi = min(optR, mid - 1);
  for (int j = optL; j <= jhi; j++) {
    ll c = INF;
    if (prv[j] != INF) {
      ll x = w(j + 1, mid);
      if (x != INF) c = prv[j] + x;
    }
    if (c <= best) { best = c; bestj = j; }
  }
  cur[mid] = best;
  solve(lo, mid - 1, optL, bestj);
  solve(mid + 1, hi, bestj, optR);
}

int main() {
  if (scanf("%d %d %lld", &n, &K, &U) != 3) return 0;
  S.assign(n + 1, 0);
  bool ok = true;
  for (int i = 1; i <= n; i++) {
    ll a;
    scanf("%lld", &a);
    if (a > U) ok = false;
    S[i] = S[i - 1] + a;
  }
  if (!ok) { printf("-1\n"); return 0; }
  prv.assign(n + 1, INF);
  cur.assign(n + 1, INF);
  for (int i = 1; i <= n; i++) prv[i] = w(1, i);
  for (layer = 2; layer <= K; layer++) {
    fill(cur.begin(), cur.end(), INF);
    solve(layer, n, layer - 1, n - 1);
    swap(prv, cur);
  }
  printf("%lld\n", prv[n] == INF ? -1LL : prv[n]);
}
