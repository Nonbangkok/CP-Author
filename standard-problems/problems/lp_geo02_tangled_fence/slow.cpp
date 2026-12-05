// Naive for lp_geo02_tangled_fence: grow a stretch from every starting piece l.
// Add pieces r = l, l + 1, ... one at a time and test the new piece against
// every earlier non-neighbouring piece of the stretch; stop at the first hit.
// O(N^3) tests when the fence is untangled: fine for N <= 400, times out at 2,000.
#include <bits/stdc++.h>
using namespace std;

typedef long long ll;
ll cross(ll ax, ll ay, ll bx, ll by) { return ax * by - ay * bx; }
int sgn(ll v) { return v > 0 ? 1 : (v < 0 ? -1 : 0); }

vector<ll> X, Y;

bool between(ll a, ll b, ll v) { return min(a, b) <= v && v <= max(a, b); }

// pieces i and j: posts i, i+1 and j, j+1
bool meet(int i, int j) {
  ll ax = X[i], ay = Y[i], bx = X[i + 1], by = Y[i + 1];
  ll cx = X[j], cy = Y[j], dx = X[j + 1], dy = Y[j + 1];
  int o1 = sgn(cross(bx - ax, by - ay, cx - ax, cy - ay));
  int o2 = sgn(cross(bx - ax, by - ay, dx - ax, dy - ay));
  int o3 = sgn(cross(dx - cx, dy - cy, ax - cx, ay - cy));
  int o4 = sgn(cross(dx - cx, dy - cy, bx - cx, by - cy));
  if (o1 != o2 && o3 != o4 && o1 != 0 && o2 != 0 && o3 != 0 && o4 != 0) return true;
  if (o1 == 0 && between(ax, bx, cx) && between(ay, by, cy)) return true;
  if (o2 == 0 && between(ax, bx, dx) && between(ay, by, dy)) return true;
  if (o3 == 0 && between(cx, dx, ax) && between(cy, dy, ay)) return true;
  if (o4 == 0 && between(cx, dx, bx) && between(cy, dy, by)) return true;
  return false;
}

int main() {
  int n;
  scanf("%d", &n);
  X.resize(n);
  Y.resize(n);
  for (int i = 0; i < n; i++) scanf("%lld %lld", &X[i], &Y[i]);
  int m = n - 1, best = 0, start = 0;
  for (int l = 0; l < m; l++) {
    int r = l;
    bool stop = false;
    for (; r < m && !stop; r++)
      for (int i = l; i + 2 <= r; i++)
        if (meet(i, r)) {
          stop = true;
          break;
        }
    int len = stop ? r - 1 - l : m - l;
    if (len > best) best = len, start = l;
  }
  printf("%d %d\n", best, start + 1);
}
