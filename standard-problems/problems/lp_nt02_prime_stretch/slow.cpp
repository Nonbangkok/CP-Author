// Naive: for every walk, test every number in [l, r] by trial division up to
// its square root. Correct, and must time out on the last subtask.
#include <bits/stdc++.h>
using namespace std;

bool is_prime(int x) {
  if (x < 2) return false;
  for (int d = 2; (long long)d * d <= x; d++)
    if (x % d == 0) return false;
  return true;
}

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int q;
  cin >> q;
  while (q--) {
    int l, r;
    cin >> l >> r;
    int count = 0;
    for (int x = l; x <= r; x++) count += is_prime(x);
    cout << count << '\n';
  }
}
