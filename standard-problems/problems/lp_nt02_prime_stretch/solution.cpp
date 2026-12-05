// Reference for lp_nt02_prime_stretch: sieve of Eratosthenes up to the largest
// r asked, O(R log log R), then prefix counts cnt[x] = number of primes <= x,
// so each walk is cnt[r] - cnt[l - 1] in O(1).
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int q;
  cin >> q;
  vector<pair<int, int>> walks(q);
  int top = 1;
  for (auto& [l, r] : walks) {
    cin >> l >> r;
    top = max(top, r);
  }
  vector<char> composite(top + 1, 0);
  composite[0] = composite[1] = 1;
  for (int i = 2; (long long)i * i <= top; i++)
    if (!composite[i])
      for (int j = i * i; j <= top; j += i) composite[j] = 1;
  vector<int> cnt(top + 1, 0);
  for (int x = 1; x <= top; x++) cnt[x] = cnt[x - 1] + !composite[x];
  for (auto [l, r] : walks) cout << cnt[r] - cnt[l - 1] << '\n';
}
