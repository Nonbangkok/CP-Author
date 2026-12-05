// Naive for lp_game01_last_stick_loses: plain recursion with no memo, run
// again for every query. Exponential in n: fine for n <= 20 (at most about
// 8 * 10^5 calls per query), hopeless once n reaches the thousands.
#include <bits/stdc++.h>
using namespace std;

vector<int> s;

bool win(int n) {
  bool canMove = false;
  for (int x : s) {
    if (x > n) break;
    canMove = true;
    if (!win(n - x)) return true;
  }
  return !canMove;
}

int main() {
  int k, q;
  cin >> k >> q;
  s.resize(k);
  for (int &x : s) cin >> x;
  sort(s.begin(), s.end());
  while (q--) {
    int n;
    cin >> n;
    cout << (win(n) ? "First" : "Second") << '\n';
  }
}
