// Naive for lp_ddp01_ticket_totals: walk x from L to R one by one. The digits
// of x are kept in an array and incremented with a carry, so the digit sum and
// x mod p are updated in O(1) amortised per step instead of re-dividing x.
// Fine for R <= 10^6 and for R - L <= 10^7; on the last subtask (R - L up to
// about 10^18) it never finishes.
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1000000007;

int main() {
  long long L, R;
  int S;
  cin >> L >> R >> S;
  int dig[21] = {0};              // dig[0] = ones digit
  int ds = 0;                     // digit sum of x
  long long t = L;
  for (int i = 0; t > 0; i++, t /= 10) {
    dig[i] = (int)(t % 10);
    ds += dig[i];
  }
  long long xm = L % MOD;         // x mod p
  long long cnt = 0, sum = 0;
  for (long long x = L;; x++) {
    if (ds == S) {
      cnt++;
      sum = (sum + xm) % MOD;
    }
    if (x == R) break;
    int i = 0;
    while (dig[i] == 9) {         // x + 1: carry through the trailing nines
      dig[i] = 0;
      ds -= 9;
      i++;
    }
    dig[i]++;
    ds++;
    xm++;
    if (xm == MOD) xm = 0;
  }
  cout << cnt << ' ' << sum << '\n';
}
