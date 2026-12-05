// Reference for lp_pst01_save_slots (Save Slots): a persistent segment tree
// of (max, count of the max) with path copying from one node pool.
// Save 0 is built once (2N - 1 nodes). "1 v i x" copies only the nodes on the
// root-to-leaf path of slot i in save v, at most ceil(log2 N) + 1 = 18 new
// nodes for N <= 10^5, and their other child is shared with save v. A query
// on save v is the ordinary segment tree query from root[v]. Every operation
// is decoded first with the key z = max + count of the last type-2 answer
// (0 before the first), and v is taken modulo the number of saves so far.
// Pool: 2 * 10^5 + 18 * 10^5 nodes x 16 bytes = about 32 MB. Recursion <= 18.
#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100000;
const int MAXQ = 100000;
const int MAXNODES = 2 * MAXN + MAXQ * 18;
int Lc[MAXNODES], Rc[MAXNODES], mx[MAXNODES], cnt[MAXNODES];
int used = 0;
int a[MAXN + 1];

void pull(int v) {
  int l = Lc[v], r = Rc[v];
  if (mx[l] > mx[r]) {
    mx[v] = mx[l];
    cnt[v] = cnt[l];
  } else if (mx[l] < mx[r]) {
    mx[v] = mx[r];
    cnt[v] = cnt[r];
  } else {
    mx[v] = mx[l];
    cnt[v] = cnt[l] + cnt[r];
  }
}

int build(int tl, int tr) {
  int v = used++;
  if (tl == tr) {
    mx[v] = a[tl];
    cnt[v] = 1;
    return v;
  }
  int tm = (tl + tr) / 2;
  Lc[v] = build(tl, tm);
  Rc[v] = build(tm + 1, tr);
  pull(v);
  return v;
}

// a copy of node `old` (save v's tree) with slot pos set to x; returns the copy
int update(int old, int tl, int tr, int pos, int x) {
  int v = used++;
  if (tl == tr) {
    mx[v] = x;
    cnt[v] = 1;
    return v;
  }
  int tm = (tl + tr) / 2;
  Lc[v] = Lc[old];
  Rc[v] = Rc[old];
  if (pos <= tm) Lc[v] = update(Lc[old], tl, tm, pos, x);
  else Rc[v] = update(Rc[old], tm + 1, tr, pos, x);
  pull(v);
  return v;
}

pair<int, int> combine(pair<int, int> p, pair<int, int> q) {
  if (p.first != q.first) return p.first > q.first ? p : q;
  return {p.first, p.second + q.second};
}

pair<int, int> query(int v, int tl, int tr, int l, int r) {
  if (l <= tl && tr <= r) return {mx[v], cnt[v]};
  int tm = (tl + tr) / 2;
  if (r <= tm) return query(Lc[v], tl, tm, l, r);
  if (l > tm) return query(Rc[v], tm + 1, tr, l, r);
  return combine(query(Lc[v], tl, tm, l, r), query(Rc[v], tm + 1, tr, l, r));
}

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, q;
  cin >> n >> q;
  for (int i = 1; i <= n; i++) cin >> a[i];
  vector<int> root;
  root.reserve(q + 1);
  root.push_back(build(1, n));
  long long z = 0;
  string out;
  for (int j = 0; j < q; j++) {
    long long t, p1, p2, p3;
    cin >> t >> p1 >> p2 >> p3;
    int v = (int)((p1 ^ z) % (long long)root.size());
    if (t == 1) {
      int i = (int)(p2 ^ z), x = (int)(p3 ^ z);
      root.push_back(update(root[v], 1, n, i, x));
    } else {
      int l = (int)(p2 ^ z), r = (int)(p3 ^ z);
      pair<int, int> res = query(root[v], 1, n, l, r);
      out += to_string(res.first) + ' ' + to_string(res.second) + '\n';
      z = res.first + res.second;
    }
  }
  cout << out;
}
