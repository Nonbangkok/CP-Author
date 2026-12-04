// Reference for lp_nt01_tile_the_floor: the largest square cell is gcd(a, b)
// (Euclid, O(log min(a, b))) and the smallest square floor is lcm(a, b),
// computed as a / g * b so nothing larger than the answer (<= 10^18) appears.
#include <bits/stdc++.h>
using namespace std;

long long gcd_ll(long long a, long long b) {
  while (b != 0) {
    long long r = a % b;
    a = b;
    b = r;
  }
  return a;
}

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int q;
  cin >> q;
  while (q--) {
    long long a, b;
    cin >> a >> b;
    long long g = gcd_ll(a, b);
    cout << g << ' ' << a / g * b << '\n';
  }
}
