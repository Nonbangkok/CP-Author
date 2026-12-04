// Naive: tries every order. Recursively pick which still-lit lantern goes
// out next, score it against its current lit neighbours (0 where there is
// none) and recurse on the rest. N! orders: 362,880 for N = 9 (fine),
// hopeless for N = 300. Recursion depth is N.
#include <bits/stdc++.h>
using namespace std;

long long best = 0;

void go(vector<long long> &lit, long long got) {
  if (lit.empty()) {
    best = max(best, got);
    return;
  }
  for (size_t i = 0; i < lit.size(); i++) {
    long long left = i > 0 ? lit[i - 1] : 0;
    long long right = i + 1 < lit.size() ? lit[i + 1] : 0;
    vector<long long> rest;
    rest.reserve(lit.size() - 1);
    for (size_t j = 0; j < lit.size(); j++)
      if (j != i) rest.push_back(lit[j]);
    go(rest, got + lit[i] * (left + right));
  }
}

int main() {
  int n;
  cin >> n;
  vector<long long> v(n);
  for (auto &x : v) cin >> x;
  go(v, 0);
  cout << best << '\n';
}
