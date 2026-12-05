// Reference for lp_ddp02_gentle_numbers: answer = F(R) - F(L - 1) mod p, where
// F(N) counts the gentle x in [1, N] (adjacent digits differ by at most D)
// with M | x. L - 1 is done on the decimal string (borrow through the zeros).
// F walks N's digits from the left with two flags:
//   tight   - the digits so far equal N's prefix, so the next one is <= N[i];
//   started - a nonzero digit has been placed. Before that the zeros are only
//             padding: they have no "last digit", so the first real digit is
//             free, and they add nothing to x mod M.
// A started, non-tight state depends only on (digits left k, last digit,
// x mod M so far), so memo[k][last][rem] is shared by both calls. The states
// that are tight or not started form one path each and are not memoised.
// O(100 * 10 * 50 * 10) per bound; recursion depth <= 101.
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1000000007;

int D, M;
string num;
long long memo[102][10][50];
bool seen[102][10][50];

long long go(int i, int last, int rem, bool tight, bool started) {
  int k = (int)num.size() - i;
  if (k == 0) return (started && rem == 0) ? 1 : 0;
  if (started && !tight && seen[k][last][rem]) return memo[k][last][rem];
  int hi = tight ? num[i] - '0' : 9;
  long long res = 0;
  for (int d = 0; d <= hi; d++) {
    if (started && abs(d - last) > D) continue;
    bool st = started || d != 0;
    res += go(i + 1, d, st ? (rem * 10 + d) % M : 0, tight && d == hi, st);
  }
  res %= MOD;
  if (started && !tight) {
    seen[k][last][rem] = true;
    memo[k][last][rem] = res;
  }
  return res;
}

long long F(const string &n) {
  num = n;
  return go(0, 0, 0, true, false);
}

string minus_one(string s) {     // s >= 1, no leading zeros
  int i = (int)s.size() - 1;
  while (s[i] == '0') s[i--] = '9';
  s[i]--;
  if (s.size() > 1 && s[0] == '0') s.erase(0, 1);
  return s;
}

int main() {
  string L, R;
  cin >> L >> R >> D >> M;
  cout << (F(R) - F(minus_one(L)) + MOD) % MOD << '\n';
}
