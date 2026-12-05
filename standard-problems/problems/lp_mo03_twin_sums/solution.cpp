// Reference for lp_mo03_twin_sums (Twin Sums): Mo's algorithm.
// cnt[v] = how many packs of weight v are in the window, cur = the number of
// pairs i < j in the window with a_i + a_j = S. A pack of weight x that
// enters the window pairs with every pack of weight S - x already inside, so
// cur += cnt[S - x] BEFORE cnt[x]++ (this way a pack never pairs with itself
// when x = S - x). Leaving is the mirror: cnt[x]-- first, then
// cur -= cnt[S - x]. The weight S - x may fall outside 1..10^6; partner[i]
// then points at slot 0, which no pack ever fills. cur reaches C(10^5, 2),
// so it is a long long. O((N + Q) sqrt(N)) moves.
#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100000;
const int MAXA = 1000000;
int a[MAXN], partner[MAXN], ql[MAXN], qr[MAXN], order_[MAXN];
int cnt[MAXA + 1];
long long ans[MAXN];

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, q, s;
  cin >> n >> q >> s;
  for (int i = 0; i < n; i++) {
    cin >> a[i];
    int p = s - a[i];
    partner[i] = (p >= 1 && p <= MAXA) ? p : 0;
  }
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
  int L = 0, R = -1;
  long long cur = 0;
  for (int t = 0; t < q; t++) {
    int i = order_[t];
    while (R < qr[i]) { R++; cur += cnt[partner[R]]; cnt[a[R]]++; }
    while (L > ql[i]) { L--; cur += cnt[partner[L]]; cnt[a[L]]++; }
    while (R > qr[i]) { cnt[a[R]]--; cur -= cnt[partner[R]]; R--; }
    while (L < ql[i]) { cnt[a[L]]--; cur -= cnt[partner[L]]; L++; }
    ans[i] = cur;
  }
  string out;
  for (int i = 0; i < q; i++) out += to_string(ans[i]) + '\n';
  cout << out;
}
