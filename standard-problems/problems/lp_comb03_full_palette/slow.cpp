// Naive: paint the boards one by one. used[c] = number of ways to paint the
// boards so far with exactly c distinct team colours among them (which ones
// counts too). A new board repeats one of those c, takes one of the K - c new
// team colours, or takes one of the W extra colours.
// O(N * K): correct, and must time out on the last subtask.
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1000000007;

int main() {
  long long n;
  int k, w;
  cin >> n >> k >> w;
  vector<long long> used(k + 1, 0), next(k + 1);
  used[0] = 1;  // no board painted yet
  for (long long board = 1; board <= n; board++) {
    for (int c = 0; c <= k; c++) {
      next[c] = used[c] * (c + w) % MOD;
      if (c > 0) next[c] = (next[c] + used[c - 1] * (k - c + 1)) % MOD;
    }
    swap(used, next);
  }
  cout << used[k] << '\n';
}
