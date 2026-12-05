// Naive: tries every merge order. At each step pick one of the (m - 1)
// adjacent pairs of the current row, pour it into one sack, recurse.
// (N - 1)! orders: 362,880 for N = 10 (fine), hopeless for N = 300.
// Recursion depth is N.
#include <bits/stdc++.h>
using namespace std;

long long best = LLONG_MAX;

void go(vector<long long> &row, long long spent) {
  if (row.size() == 1) {
    best = min(best, spent);
    return;
  }
  for (size_t i = 0; i + 1 < row.size(); i++) {
    vector<long long> next;
    next.reserve(row.size() - 1);
    for (size_t j = 0; j < i; j++) next.push_back(row[j]);
    next.push_back(row[i] + row[i + 1]);
    for (size_t j = i + 2; j < row.size(); j++) next.push_back(row[j]);
    go(next, spent + row[i] + row[i + 1]);
  }
}

int main() {
  int n;
  cin >> n;
  vector<long long> w(n);
  for (auto &x : w) cin >> x;
  go(w, 0);
  cout << best << '\n';
}
