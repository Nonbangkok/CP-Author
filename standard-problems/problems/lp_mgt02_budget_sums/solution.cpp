// Reference for lp_mgt02_budget_sums (Budget Sums): a merge sort tree stored
// level by level, plus prefix sums. lv[d][lo..hi] holds the sorted requests
// of the depth-d node that covers [lo, hi]; pre[d][i] = lv[d][lo] + ... +
// lv[d][i] inside that node. In a fully covered node, a binary search finds
// the first request > x at position L: the requests before it are paid in
// full (pre[d][L - 1]), the other hi - L + 1 are capped at x. So the node adds
// pre[d][L - 1] + x * (hi - L + 1). O(N log N) build and memory, O(log^2 N)
// per query, answered online. The total reaches 10^5 * 10^9 = 10^14, so sums
// and the key are 64-bit; the key is the previous total mod 10^6.
// Memory: 18 levels x 10^5 x (4 + 8) bytes = about 21.6 MB. Recursion <= 18.
#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100000;
const int LOG = 18;  // depth of a node is at most ceil(log2(10^5)) = 17
const long long KEY_MOD = 1000000;
int n;
int a[MAXN];
int lv[LOG][MAXN];
long long pre[LOG][MAXN];
long long total;

void build(int d, int lo, int hi) {
  if (lo == hi) {
    lv[d][lo] = a[lo];
  } else {
    int mid = (lo + hi) / 2;
    build(d + 1, lo, mid);
    build(d + 1, mid + 1, hi);
    merge(lv[d + 1] + lo, lv[d + 1] + mid + 1, lv[d + 1] + mid + 1, lv[d + 1] + hi + 1, lv[d] + lo);
  }
  long long run = 0;
  for (int i = lo; i <= hi; i++) {
    run += lv[d][i];
    pre[d][i] = run;
  }
}

void query(int d, int lo, int hi, int l, int r, int x) {
  if (r < lo || hi < l) return;
  if (l <= lo && hi <= r) {
    const int *s = lv[d];
    int L = lo, R = hi + 1;  // first position in [lo, hi + 1) whose request > x
    while (L < R) {
      int m = (L + R) / 2;
      if (s[m] <= x) L = m + 1;
      else R = m;
    }
    if (L > lo) total += pre[d][L - 1];
    total += (long long)x * (hi - L + 1);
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
  long long key = 0;
  string out;
  for (int j = 0; j < q; j++) {
    long long el, er, ex;
    cin >> el >> er >> ex;
    int l = (int)(el ^ key), r = (int)(er ^ key), x = (int)(ex ^ key);
    total = 0;
    query(0, 0, n - 1, l - 1, r - 1, x);
    out += to_string(total) + '\n';
    key = total % KEY_MOD;
  }
  cout << out;
}
