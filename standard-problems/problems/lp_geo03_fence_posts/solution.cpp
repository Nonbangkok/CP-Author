// Reference for lp_geo03_fence_posts.
// Rope = convex hull by Andrew's monotone chain: sort, drop repeated posts,
// build the lower and upper chains and pop while the last turn is not a strict
// left turn (cross <= 0), which also drops posts in the middle of a side.
// Twice the area = a fan of triangles from hull[0]; the hull is counter-clockwise
// and strictly convex, so every term is > 0 and every partial sum is at most the
// total, at most 2 * (2 * 10^9)^2 = 8 * 10^18 < 9.22 * 10^18.
// Sheep: binary search for the fan triangle (hull[0], hull[i], hull[i+1]) whose
// wedge holds the sheep, then one cross product against the side hull[i]-hull[i+1].
// O((N + M) log N). One cross product of differences is at most 8 * 10^18 too.
#include <bits/stdc++.h>
using namespace std;

struct P {
  long long x, y;
  bool operator<(const P &o) const { return x != o.x ? x < o.x : y < o.y; }
  bool operator==(const P &o) const { return x == o.x && y == o.y; }
};
P operator-(P a, P b) { return {a.x - b.x, a.y - b.y}; }
long long cross(P a, P b) { return a.x * b.y - a.y * b.x; }
long long cross(P o, P a, P b) { return cross(a - o, b - o); }

vector<P> buildHull(vector<P> p) {
  sort(p.begin(), p.end());
  p.erase(unique(p.begin(), p.end()), p.end());
  int n = p.size();
  if (n == 1) return p;
  vector<P> h(2 * n);
  int k = 0;
  for (int i = 0; i < n; i++) {
    while (k >= 2 && cross(h[k - 2], h[k - 1], p[i]) <= 0) k--;
    h[k++] = p[i];
  }
  for (int i = n - 2, lo = k + 1; i >= 0; i--) {
    while (k >= lo && cross(h[k - 2], h[k - 1], p[i]) <= 0) k--;
    h[k++] = p[i];
  }
  h.resize(k - 1);
  return h;
}

// 0 = outside, 1 = on the rope, 2 = inside
int locate(const vector<P> &h, P q) {
  int k = h.size();
  if (k == 1) return q == h[0] ? 1 : 0;
  if (k == 2) {
    if (cross(h[0], h[1], q) != 0) return 0;
    bool in = min(h[0].x, h[1].x) <= q.x && q.x <= max(h[0].x, h[1].x) &&
              min(h[0].y, h[1].y) <= q.y && q.y <= max(h[0].y, h[1].y);
    return in ? 1 : 0;
  }
  long long c1 = cross(h[0], h[1], q), ck = cross(h[0], h[k - 1], q);
  if (c1 < 0 || ck > 0) return 0;
  int lo = 1, hi = k - 1;                  // cross(h0, h[lo], q) >= 0 > cross(h0, h[hi], q) (or hi = k - 1)
  while (hi - lo > 1) {
    int mid = (lo + hi) / 2;
    if (cross(h[0], h[mid], q) >= 0) lo = mid;
    else hi = mid;
  }
  long long c = cross(h[lo], h[lo + 1], q);
  if (c < 0) return 0;
  if (c == 0 || c1 == 0 || ck == 0) return 1;
  return 2;
}

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, m;
  cin >> n >> m;
  vector<P> p(n);
  for (auto &q : p) cin >> q.x >> q.y;
  vector<P> h = buildHull(p);
  long long area2 = 0;
  for (int i = 1; i + 1 < (int)h.size(); i++) area2 += cross(h[0], h[i], h[i + 1]);
  long long cnt[3] = {0, 0, 0};
  for (int j = 0; j < m; j++) {
    P q;
    cin >> q.x >> q.y;
    cnt[locate(h, q)]++;
  }
  cout << h.size() << ' ' << area2 << '\n' << cnt[2] << ' ' << cnt[1] << ' ' << cnt[0] << '\n';
}
