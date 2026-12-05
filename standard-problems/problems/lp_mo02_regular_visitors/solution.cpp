// Reference for lp_mo02_regular_visitors (Regular Visitors): Mo's algorithm.
// Queries are sorted by (block of l, r), with r descending in odd blocks
// (odd-even order). The window [L, R] moves one entry at a time; cnt[v] is
// how often member v appears in the window and cur is how many members appear
// at least K times. A member's status changes only when cnt[v] crosses K, so
// each move is O(1): adding makes cnt reach K exactly once, removing leaves K
// exactly once. Total O((N + Q) sqrt(N)) moves for B = N / sqrt(Q).
#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100000;
const int MAXV = 100000;
int a[MAXN], ql[MAXN], qr[MAXN], order_[MAXN], ans[MAXN];
int cnt[MAXV + 1];

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, q, k;
  cin >> n >> q >> k;
  for (int i = 0; i < n; i++) cin >> a[i];
  for (int i = 0; i < q; i++) {
    cin >> ql[i] >> qr[i];
    ql[i]--;
    qr[i]--;
    order_[i] = i;
  }
  int B = max(1, (int)(n / sqrt((double)q)));
  sort(order_, order_ + q, [&](int x, int y) {
    int bx = ql[x] / B, by = ql[y] / B;
    if (bx != by) return bx < by;
    return (bx & 1) ? qr[x] > qr[y] : qr[x] < qr[y];
  });
  int L = 0, R = -1, cur = 0;
  for (int t = 0; t < q; t++) {
    int i = order_[t];
    while (R < qr[i]) { R++; if (++cnt[a[R]] == k) cur++; }
    while (L > ql[i]) { L--; if (++cnt[a[L]] == k) cur++; }
    while (R > qr[i]) { if (cnt[a[R]]-- == k) cur--; R--; }
    while (L < ql[i]) { if (cnt[a[L]]-- == k) cur--; L++; }
    ans[i] = cur;
  }
  string out;
  for (int i = 0; i < q; i++) out += to_string(ans[i]) + '\n';
  cout << out;
}
