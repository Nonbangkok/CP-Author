// Reference for lp_spt01_peak_finder (Peak Finder): a sparse table of
// positions. sp[k][i] = the leftmost position of the maximum on
// [i, i + 2^k - 1]. better(i, j) keeps the higher post and, on equal
// heights, the smaller index: that is a maximum under the total order
// (h, -index), so it is idempotent and the two overlapping halves of a query
// may share positions. O(N log N) build, O(1) per query.
// Memory: 18 levels x (2*10^5 + 1) ints = about 14.4 MB.
#include <bits/stdc++.h>
using namespace std;

const int MAXN = 200000;
const int LOG = 18;  // 2^17 <= 200000 < 2^18
int h[MAXN + 1];
int sp[LOG][MAXN + 1];
int lg[MAXN + 1];

inline int better(int i, int j) {
  if (h[i] != h[j]) return h[i] > h[j] ? i : j;
  return i < j ? i : j;
}

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, q;
  cin >> n >> q;
  for (int i = 1; i <= n; i++) cin >> h[i];
  lg[1] = 0;
  for (int i = 2; i <= n; i++) lg[i] = lg[i / 2] + 1;
  for (int i = 1; i <= n; i++) sp[0][i] = i;
  for (int k = 1; (1 << k) <= n; k++)
    for (int i = 1; i + (1 << k) - 1 <= n; i++)
      sp[k][i] = better(sp[k - 1][i], sp[k - 1][i + (1 << (k - 1))]);
  string out;
  for (int j = 0; j < q; j++) {
    int l, r;
    cin >> l >> r;
    int k = lg[r - l + 1];
    int p = better(sp[k][l], sp[k][r - (1 << k) + 1]);
    out += to_string(h[p]) + ' ' + to_string(p) + '\n';
  }
  cout << out;
}
