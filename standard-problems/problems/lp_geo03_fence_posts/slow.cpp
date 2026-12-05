// Naive for lp_geo03_fence_posts: gift wrapping and a side-by-side check.
// Start at the lowest (then leftmost) post; from each corner pick the post that
// every other post is to the left of (the farthest one when several are on one
// line), until the walk is back at the start: O(N * h). A sheep is inside when it
// is strictly left of every side, on the rope when it is left of or on every side
// and on at least one: O(h) per sheep. Fine for N, M <= 5,000; times out on
// 60,001 corners and 10^5 sheep.
#include <bits/stdc++.h>
using namespace std;

typedef long long ll;
ll cr(ll ox, ll oy, ll ax, ll ay, ll bx, ll by) { return (ax - ox) * (by - oy) - (ay - oy) * (bx - ox); }
int main() {
  int n, m;
  scanf("%d %d", &n, &m);
  vector<pair<ll, ll>> raw(n);
  for (auto &[x, y] : raw) scanf("%lld %lld", &x, &y);
  sort(raw.begin(), raw.end());
  raw.erase(unique(raw.begin(), raw.end()), raw.end());
  n = raw.size();
  vector<ll> X(n), Y(n);
  for (int i = 0; i < n; i++) X[i] = raw[i].first, Y[i] = raw[i].second;

  vector<int> hull;
  if (n == 1) {
    hull.push_back(0);
  } else {
    int s = 0;
    for (int i = 1; i < n; i++)
      if (Y[i] < Y[s] || (Y[i] == Y[s] && X[i] < X[s])) s = i;
    int cur = s;
    do {
      hull.push_back(cur);
      int nxt = (cur == 0) ? 1 : 0;
      for (int i = 0; i < n; i++) {
        if (i == cur) continue;
        ll c = cr(X[cur], Y[cur], X[nxt], Y[nxt], X[i], Y[i]);
        // i is to the right of cur->nxt, or on the same line and farther away
        if (c < 0 || (c == 0 && llabs(X[i] - X[cur]) + llabs(Y[i] - Y[cur]) > llabs(X[nxt] - X[cur]) + llabs(Y[nxt] - Y[cur])))
          nxt = i;
      }
      cur = nxt;
    } while (cur != s && (int)hull.size() <= n);
  }
  int k = hull.size();
  // twice the area by the shoelace formula on differences from the first corner
  __int128 area = 0;
  for (int i = 1; i + 1 < k; i++)
    area += cr(X[hull[0]], Y[hull[0]], X[hull[i]], Y[hull[i]], X[hull[i + 1]], Y[hull[i + 1]]);

  ll in = 0, on = 0, out = 0;
  for (int j = 0; j < m; j++) {
    ll qx, qy;
    scanf("%lld %lld", &qx, &qy);
    if (k == 1) {
      (qx == X[hull[0]] && qy == Y[hull[0]]) ? on++ : out++;
      continue;
    }
    if (k == 2) {
      ll ax = X[hull[0]], ay = Y[hull[0]], bx = X[hull[1]], by = Y[hull[1]];
      bool ok = cr(ax, ay, bx, by, qx, qy) == 0 && min(ax, bx) <= qx && qx <= max(ax, bx) &&
                min(ay, by) <= qy && qy <= max(ay, by);
      ok ? on++ : out++;
      continue;
    }
    bool anyZero = false, anyNeg = false;
    for (int i = 0; i < k; i++) {
      int a = hull[i], b = hull[(i + 1) % k];
      ll c = cr(X[a], Y[a], X[b], Y[b], qx, qy);
      if (c < 0) { anyNeg = true; break; }
      if (c == 0) anyZero = true;
    }
    if (anyNeg) out++;
    else if (anyZero) on++;
    else in++;
  }
  printf("%d %lld\n%lld %lld %lld\n", k, (ll)area, in, on, out);
}
