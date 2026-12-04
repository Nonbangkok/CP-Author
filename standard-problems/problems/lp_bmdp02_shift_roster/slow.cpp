// Naive: try every assignment of shifts to staff with next_permutation,
// O(N! * N). Fine for N <= 9 (362,880 assignments), times out on the last
// subtask (N = 16 is 2 * 10^13 assignments).
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n;
  cin >> n;
  vector<vector<long long>> c(n, vector<long long>(n));
  for (auto &row : c)
    for (auto &x : row) cin >> x;
  vector<int> shift(n);
  iota(shift.begin(), shift.end(), 0);
  long long best = LLONG_MAX;
  do {
    long long total = 0;
    for (int i = 0; i < n; i++) total += c[i][shift[i]];
    best = min(best, total);
  } while (next_permutation(shift.begin(), shift.end()));
  cout << best << '\n';
}
