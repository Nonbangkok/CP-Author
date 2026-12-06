// Reference for lp_pst02_kth_lantern (K-th Lantern): persistent count trees
// over the compressed brightness values, one version per prefix.
// root[i] = root[i - 1] with one more lantern of brightness rank c(a_i), so
// cnt(root[r]) - cnt(root[l - 1]) on a value range counts the lanterns of
// [l, r] in it. The two notes of a query together are the four roots
// +root[r1] -root[l1 - 1] +root[r2] -root[l2 - 1]: descend them together,
// going left while the combined left count is at least k. O(log N) per query,
// answered online. Node 0 is the empty tree (its children are itself), so
// root[0] = 0 needs no build. The key is the previous answer mod 10^6.
// Pool: 1 + 18 * 10^5 nodes x 12 bytes = about 22 MB. Recursion <= 18.
#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100000;
const int MAXNODES = 1 + MAXN * 18;
int Lc[MAXNODES], Rc[MAXNODES], cnt[MAXNODES];
int used = 1;  // node 0 = empty tree

// a copy of version `old` with one more value at rank pos; [tl, tr] = node's range
int insert(int old, int tl, int tr, int pos) {
  int v = used++;
  cnt[v] = cnt[old] + 1;
  if (tl < tr) {
    int tm = (tl + tr) / 2;
    if (pos <= tm) {
      Lc[v] = insert(Lc[old], tl, tm, pos);
      Rc[v] = Rc[old];  // shared with the old version
    } else {
      Lc[v] = Lc[old];  // shared with the old version
      Rc[v] = insert(Rc[old], tm + 1, tr, pos);
    }
  }
  return v;
}

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, q;
  cin >> n >> q;
  vector<int> a(n + 1);
  for (int i = 1; i <= n; i++) cin >> a[i];
  vector<int> vals(a.begin() + 1, a.end());
  sort(vals.begin(), vals.end());
  vals.erase(unique(vals.begin(), vals.end()), vals.end());
  int m = vals.size();
  vector<int> root(n + 1, 0);
  for (int i = 1; i <= n; i++) {
    int pos = lower_bound(vals.begin(), vals.end(), a[i]) - vals.begin();
    root[i] = insert(root[i - 1], 0, m - 1, pos);
  }
  long long z = 0;
  string out;
  for (int j = 0; j < q; j++) {
    long long e1, e2, e3, e4, e5;
    cin >> e1 >> e2 >> e3 >> e4 >> e5;
    int l1 = (int)(e1 ^ z), r1 = (int)(e2 ^ z), l2 = (int)(e3 ^ z), r2 = (int)(e4 ^ z);
    long long k = e5 ^ z;
    int A = root[r1], B = root[l1 - 1], C = root[r2], D = root[l2 - 1];
    int tl = 0, tr = m - 1;
    while (tl < tr) {
      int tm = (tl + tr) / 2;
      long long left = (long long)cnt[Lc[A]] - cnt[Lc[B]] + cnt[Lc[C]] - cnt[Lc[D]];
      if (k <= left) {
        A = Lc[A], B = Lc[B], C = Lc[C], D = Lc[D];
        tr = tm;
      } else {
        k -= left;
        A = Rc[A], B = Rc[B], C = Rc[C], D = Rc[D];
        tl = tm + 1;
      }
    }
    out += to_string(vals[tl]) + '\n';
    z = vals[tl] % 1000000;
  }
  cout << out;
}
