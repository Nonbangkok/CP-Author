// Naive: factorise every a_i by trial division up to its square root,
// O(sqrt(a_i)) per number. Correct, and must time out on the last subtask.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n;
  cin >> n;
  while (n--) {
    int x;
    cin >> x;
    int divisors = 1, squares = 1;
    for (int p = 2; (long long)p * p <= x; p++) {
      int e = 0;
      while (x % p == 0) {
        x /= p;
        e++;
      }
      divisors *= e + 1;
      squares *= e / 2 + 1;
    }
    if (x > 1) divisors *= 2;  // one prime factor larger than the square root is left
    cout << divisors << ' ' << squares << '\n';
  }
}
