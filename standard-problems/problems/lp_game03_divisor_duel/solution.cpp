// Reference for lp_game03_divisor_duel: Sprague-Grundy. g[s] = mex of g[s - d]
// over the divisors d of s with 1 < d < s, with the divisor lists built by a
// harmonic sieve (for every d, walk 2d, 3d, ...): O(A log A) for A = max pile.
// A test is a sum of one-pile games, so First wins iff the XOR of g is not 0.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int t;
  cin >> t;
  vector<vector<int>> tests(t);
  int top = 1;
  for (auto &piles : tests) {
    int n;
    cin >> n;
    piles.resize(n);
    for (int &s : piles) {
      cin >> s;
      top = max(top, s);
    }
  }
  vector<vector<int>> divs(top + 1);
  for (int d = 2; 2 * d <= top; d++)
    for (int s = 2 * d; s <= top; s += d) divs[s].push_back(d);
  // seen(64) is enough: the largest g[s] for s <= 2 * 10^5 is 17 (checked).
  vector<int> g(top + 1, 0), seen(64, -1);
  for (int s = 1; s <= top; s++) {
    for (int d : divs[s]) seen[g[s - d]] = s;
    int m = 0;
    while (seen[m] == s) m++;
    g[s] = m;
  }
  string out;
  for (auto &piles : tests) {
    int x = 0;
    for (int s : piles) x ^= g[s];
    out += x ? "First\n" : "Second\n";
  }
  cout << out;
}
