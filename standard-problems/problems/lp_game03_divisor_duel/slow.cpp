// Naive for lp_game03_divisor_duel: Grundy values up to the largest pile,
// trying every d from 2 to s - 1 for every s: O(A^2). Fine for piles of at
// most 5,000 stones, times out once a pile has 2 * 10^5 stones.
#include <bits/stdc++.h>
using namespace std;

int main() {
  int t;
  scanf("%d", &t);
  vector<vector<int>> tests(t);
  int top = 1;
  for (auto &piles : tests) {
    int n;
    scanf("%d", &n);
    piles.resize(n);
    for (int &s : piles) {
      scanf("%d", &s);
      top = max(top, s);
    }
  }
  vector<int> g(top + 1, 0);
  for (int s = 1; s <= top; s++) {
    set<int> reach;
    for (int d = 2; d < s; d++)
      if (s % d == 0) reach.insert(g[s - d]);
    int m = 0;
    while (reach.count(m)) m++;
    g[s] = m;
  }
  for (auto &piles : tests) {
    int x = 0;
    for (int s : piles) x ^= g[s];
    puts(x ? "First" : "Second");
  }
}
