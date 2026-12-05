// Reference for lp_dpp03_dice_totals: cur[s] = number of ways the dice so far
// show total s (mod 10^9 + 7). Adding die i (faces 1..F_i):
//   next[s] = cur[s-1] + cur[s-2] + ... + cur[s-F_i],
// a range of the previous row, read off its prefix sums. Only two rows of
// S + 1 values are kept (a full N x S table of long long would be 72 MB, past
// the 32 MB limit). O(N * S) time, O(S) memory.
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1000000007;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, total;
  cin >> n >> total;
  vector<long long> cur(total + 1, 0), nxt(total + 1, 0), pre(total + 2, 0);
  cur[0] = 1;  // no dice yet: total 0, one way
  for (int i = 0; i < n; i++) {
    int f;
    cin >> f;
    // pre[t] = cur[0] + ... + cur[t - 1]
    for (int t = 0; t <= total; t++) pre[t + 1] = (pre[t] + cur[t]) % MOD;
    nxt[0] = 0;
    for (int s = 1; s <= total; s++) {
      int lo = max(0, s - f);  // cur[lo .. s-1]
      nxt[s] = (pre[s] - pre[lo] + MOD) % MOD;
    }
    swap(cur, nxt);
  }
  cout << cur[total] << '\n';
}
