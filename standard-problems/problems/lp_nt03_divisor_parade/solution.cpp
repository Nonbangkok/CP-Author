// Reference for lp_nt03_divisor_parade: smallest-prime-factor sieve up to the
// largest a_i (O(A log log A)), then each a_i = p1^e1 * ... * pk^ek splits in
// O(log a_i) steps. Divisors: prod (e + 1). Square divisors use only even
// exponents 0, 2, ..., so each prime offers floor(e / 2) + 1 choices.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n;
  cin >> n;
  vector<int> a(n);
  int top = 1;
  for (int& x : a) {
    cin >> x;
    top = max(top, x);
  }
  vector<int> spf(top + 1);
  iota(spf.begin(), spf.end(), 0);  // spf[x] = x until a smaller prime claims it
  for (int i = 2; (long long)i * i <= top; i++)
    if (spf[i] == i)
      for (int j = i * i; j <= top; j += i)
        if (spf[j] == j) spf[j] = i;
  for (int x : a) {
    int divisors = 1, squares = 1;
    while (x > 1) {
      int p = spf[x], e = 0;
      while (x % p == 0) {
        x /= p;
        e++;
      }
      divisors *= e + 1;
      squares *= e / 2 + 1;
    }
    cout << divisors << ' ' << squares << '\n';
  }
}
