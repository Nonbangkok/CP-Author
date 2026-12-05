// Naive for lp_ddp02_gentle_numbers: walk x from L to R in unsigned 64-bit and
// test each x directly (its digits, then x mod M). Fine for R <= 10^6 and for
// R <= 10^18 with R - L <= 10^6. A bound with more than 19 digits does not fit
// in 64 bits; then the walk runs from 1 (for L) or to 2^64 - 1 (for R)
// instead, which is still far too many numbers, so on the last subtask
// (100-digit bounds) it times out rather than giving a wrong answer.
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1000000007;

// A bound that does not fit becomes `fallback`: 1 for L, 2^64 - 1 for R.
unsigned long long parse(const string &s, unsigned long long fallback) {
  if (s.size() > 19) return fallback;
  return stoull(s);
}

int main() {
  string Ls, Rs;
  int D, M;
  cin >> Ls >> Rs >> D >> M;
  unsigned long long lo = parse(Ls, 1), hi = parse(Rs, ULLONG_MAX);
  long long count = 0;
  for (unsigned long long x = lo;; x++) {
    if (x % M == 0) {
      bool ok = true;
      int prev = (int)(x % 10);
      for (unsigned long long y = x / 10; y > 0 && ok; y /= 10) {
        int d = (int)(y % 10);
        if (abs(d - prev) > D) ok = false;
        prev = d;
      }
      if (ok) count++;
    }
    if (x == hi) break;
  }
  cout << count % MOD << '\n';
}
