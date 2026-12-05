// Reference for lp_dpp01_rising_skyline: length of the longest strictly
// increasing subsequence in O(N log N). tails[k] = the smallest last height of
// an increasing run of length k + 1 seen so far; tails stays sorted, and each
// height replaces the first tail that is >= it (lower_bound, because equal
// heights may not follow each other). The answer is tails.size().
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n;
  cin >> n;
  vector<int> tails;
  tails.reserve(n);
  for (int i = 0; i < n; i++) {
    int x;
    cin >> x;
    auto it = lower_bound(tails.begin(), tails.end(), x);
    if (it == tails.end())
      tails.push_back(x);
    else
      *it = x;
  }
  cout << tails.size() << '\n';
}
