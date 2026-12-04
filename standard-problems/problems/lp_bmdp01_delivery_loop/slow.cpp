// Naive: try every order of shops 2..N with next_permutation and add up the
// loop, O((N-1)! * N). Fine for N <= 9 (8! = 40,320 orders), times out on the
// last subtask (N = 14 is 13! = 6.2 * 10^9 orders).
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n;
  cin >> n;
  vector<vector<long long>> d(n, vector<long long>(n));
  for (auto &row : d)
    for (auto &x : row) cin >> x;
  vector<int> order;
  for (int i = 1; i < n; i++) order.push_back(i);
  long long best = LLONG_MAX;
  do {
    long long total = d[0][order[0]];
    for (int i = 0; i + 1 < (int)order.size(); i++) total += d[order[i]][order[i + 1]];
    total += d[order.back()][0];
    best = min(best, total);
  } while (next_permutation(order.begin(), order.end()));
  cout << best << '\n';
}
