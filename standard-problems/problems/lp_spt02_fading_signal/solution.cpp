// Reference for lp_spt02_fading_signal (Fading Signal): gcd is idempotent,
// so a sparse table sp[k][i] = gcd(a_i .. a_{i + 2^k - 1}) works. Seen from a
// fixed l, gcd(a_l .. a_r) never grows as r grows, so "strength still > k" is
// true for a prefix of r and false after it. Binary lifting over the table
// finds the longest such prefix: from the largest k down, take the block of
// 2^k stations starting at pos when the gcd stays > k after it. The blocks
// taken are disjoint and consecutive. The answer is the first station after
// that prefix, or -1 when the prefix reaches N. O(N log N + Q log N).
// Memory: 17 levels x (10^5 + 1) ints = about 6.8 MB.
#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100000;
const int LOG = 17;  // 2^16 <= 100000 < 2^17
int sp[LOG][MAXN + 1];

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, q;
  cin >> n >> q;
  for (int i = 1; i <= n; i++) cin >> sp[0][i];
  for (int k = 1; (1 << k) <= n; k++)
    for (int i = 1; i + (1 << k) - 1 <= n; i++)
      sp[k][i] = gcd(sp[k - 1][i], sp[k - 1][i + (1 << (k - 1))]);
  string out;
  for (int j = 0; j < q; j++) {
    int l, lim;
    cin >> l >> lim;
    int pos = l, g = 0;  // g = gcd(a_l .. a_{pos-1}), 0 for an empty prefix
    for (int k = LOG - 1; k >= 0; k--) {
      if (pos + (1 << k) - 1 > n) continue;
      int h = gcd(g, sp[k][pos]);
      if (h > lim) {
        g = h;
        pos += 1 << k;
      }
    }
    out += (pos <= n ? to_string(pos) : string("-1")) + '\n';
  }
  cout << out;
}
