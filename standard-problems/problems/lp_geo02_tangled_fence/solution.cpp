// Reference for lp_geo02_tangled_fence.
// Pieces s_0 .. s_{m-1} (m = N - 1), s_i joins post i and post i + 1 (0-based).
// first[i] = the smallest j >= i + 2 whose piece meets s_i (touching counts), or m.
// Pieces l .. r form an untangled stretch exactly when no i in [l, r] has
// first[i] <= r; pieces after r have first > r anyway, so the stretch starting
// at l can reach r = min(first[i] for i >= l) - 1. One suffix minimum gives
// every start. O(N^2) intersection tests.
// Bound: |x|, |y| <= 10^9, so a difference is at most 2 * 10^9 and one cross
// product at most 2 * (2 * 10^9)^2 = 8 * 10^18 < 9.22 * 10^18: long long is enough.
#include <bits/stdc++.h>
using namespace std;

struct P {
  long long x, y;
};
P operator-(P a, P b) { return {a.x - b.x, a.y - b.y}; }
long long cross(P a, P b) { return a.x * b.y - a.y * b.x; }
int sgn(long long v) { return (v > 0) - (v < 0); }

// p is on the line of a-b already; is it inside the box of a-b?
bool onSeg(P a, P b, P p) {
  return min(a.x, b.x) <= p.x && p.x <= max(a.x, b.x) && min(a.y, b.y) <= p.y && p.y <= max(a.y, b.y);
}

bool meet(P a, P b, P c, P d) {
  int d1 = sgn(cross(b - a, c - a)), d2 = sgn(cross(b - a, d - a));
  int d3 = sgn(cross(d - c, a - c)), d4 = sgn(cross(d - c, b - c));
  if (d1 * d2 < 0 && d3 * d4 < 0) return true;
  if (d1 == 0 && onSeg(a, b, c)) return true;
  if (d2 == 0 && onSeg(a, b, d)) return true;
  if (d3 == 0 && onSeg(c, d, a)) return true;
  if (d4 == 0 && onSeg(c, d, b)) return true;
  return false;
}

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n;
  cin >> n;
  vector<P> p(n);
  for (auto &q : p) cin >> q.x >> q.y;
  int m = n - 1;
  vector<int> first(m, m);
  for (int i = 0; i < m; i++)
    for (int j = i + 2; j < m; j++)
      if (meet(p[i], p[i + 1], p[j], p[j + 1])) {
        first[i] = j;
        break;
      }
  int best = 0, start = 0, reach = m;
  for (int l = m - 1; l >= 0; l--) {
    reach = min(reach, first[l]);
    if (reach - l >= best) best = reach - l, start = l;
  }
  cout << best << ' ' << start + 1 << '\n';
}
