// Reference for lp_ddp01_ticket_totals: answer = F(R) - F(L - 1), where F(N)
// gives (how many x in [0, N] have digit sum S, the sum of those x mod p).
// F walks N's digits from the left with a tight flag. Leading zeros add 0 to
// the digit sum, so no started flag is needed. A non-tight state depends only
// on (digits left k, digit sum still needed s), so memo[k][s] holds (count,
// sum of the k-digit tails) and is shared by both calls. When digit d sits in
// front of k - 1 more digits, each of the c tails gains d * 10^(k-1), so the
// sum grows by d * 10^(k-1) * c + (sum of tails).
// The count is exact (at most 10^18 + 1 numbers, fits in long long); the
// sum is kept mod 10^9 + 7. O(19 * 163 * 10) per test.
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1000000007;

string num;                       // digits of the bound N
long long pw[20];                 // pw[k] = 10^k mod p
pair<long long, long long> memo[20][163];
bool seen[20][163];

// i = next digit of num to choose, s = digit sum still needed
pair<long long, long long> go(int i, int s, bool tight) {
  int k = (int)num.size() - i;    // digits left, including this one
  if (k == 0) return {s == 0 ? 1 : 0, 0};
  if (!tight && seen[k][s]) return memo[k][s];
  int hi = tight ? num[i] - '0' : 9;
  long long cnt = 0, sum = 0;
  for (int d = 0; d <= hi && d <= s; d++) {
    auto [c, t] = go(i + 1, s - d, tight && d == hi);
    cnt += c;
    sum = (sum + d * pw[k - 1] % MOD * (c % MOD) + t) % MOD;
  }
  if (!tight) {
    seen[k][s] = true;
    memo[k][s] = {cnt, sum};
  }
  return {cnt, sum};
}

pair<long long, long long> F(long long n, int s) {
  num = to_string(n);
  return go(0, s, true);
}

int main() {
  long long L, R;
  int S;
  cin >> L >> R >> S;
  pw[0] = 1;
  for (int k = 1; k < 20; k++) pw[k] = pw[k - 1] * 10 % MOD;
  auto [cr, sr] = F(R, S);
  auto [cl, sl] = F(L - 1, S);
  cout << cr - cl << ' ' << (sr - sl + MOD) % MOD << '\n';
}
