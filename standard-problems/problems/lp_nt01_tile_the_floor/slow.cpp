// Naive: try every side d from min(a, b) downward until d divides both, so
// O(min(a, b)) per tile model. Correct, and must time out on the last subtask.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int q;
  cin >> q;
  while (q--) {
    long long a, b;
    cin >> a >> b;
    long long g = 1;
    for (long long d = min(a, b); d >= 1; d--)
      if (a % d == 0 && b % d == 0) {
        g = d;
        break;
      }
    cout << g << ' ' << a / g * b << '\n';
  }
}
