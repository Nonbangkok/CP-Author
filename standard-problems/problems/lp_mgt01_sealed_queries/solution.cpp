// Reference for lp_mgt01_sealed_queries (Sealed Queries): a merge sort tree
// stored level by level. lv[d][lo..hi] holds the sorted prices of the depth-d
// node that covers [lo, hi], built by merging its two children one level
// down. A query visits O(log N) fully covered nodes; in each, a binary search
// finds the first price > x, so the prices before it are the node's prices
// <= x: their number adds to the count, and the one just before it is the
// node's largest price <= x. O(N log N) build and memory, O(log^2 N) per
// query, answered online: each query is decoded with the previous count.
// Memory: 18 levels x 10^5 ints = about 7.2 MB. Recursion depth <= 18.
#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100000;
const int LOG = 18;  // depth of a node is at most ceil(log2(10^5)) = 17
int n;
int a[MAXN];
int lv[LOG][MAXN];
int cnt, best;

void build(int d, int lo, int hi) {
  if (lo == hi) {
    lv[d][lo] = a[lo];
    return;
  }
  int mid = (lo + hi) / 2;
  build(d + 1, lo, mid);
  build(d + 1, mid + 1, hi);
  merge(lv[d + 1] + lo, lv[d + 1] + mid + 1, lv[d + 1] + mid + 1, lv[d + 1] + hi + 1, lv[d] + lo);
}

void query(int d, int lo, int hi, int l, int r, int x) {
  if (r < lo || hi < l) return;
  if (l <= lo && hi <= r) {
    const int *s = lv[d];
    int L = lo, R = hi + 1;  // first position in [lo, hi + 1) whose price > x
    while (L < R) {
      int m = (L + R) / 2;
      if (s[m] <= x) L = m + 1;
      else R = m;
    }
    cnt += L - lo;
    if (L > lo && s[L - 1] > best) best = s[L - 1];
    return;
  }
  int mid = (lo + hi) / 2;
  query(d + 1, lo, mid, l, r, x);
  query(d + 1, mid + 1, hi, l, r, x);
}

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int q;
  cin >> n >> q;
  for (int i = 0; i < n; i++) cin >> a[i];
  build(0, 0, n - 1);
  int last = 0;
  string out;
  for (int j = 0; j < q; j++) {
    int l, r, x;
    cin >> l >> r >> x;
    l ^= last;
    r ^= last;
    x ^= last;
    cnt = 0;
    best = -1;
    query(0, 0, n - 1, l - 1, r - 1, x);
    out += to_string(cnt) + ' ' + to_string(best) + '\n';
    last = cnt;
  }
  cout << out;
}
