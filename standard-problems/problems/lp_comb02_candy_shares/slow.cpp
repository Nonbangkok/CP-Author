// Naive: a fresh DP for every query. ways[c] = number of ways to hand exactly c
// candies to the kids seen so far, each at least L; adding one kid gives
// new[c] = ways[0] + ... + ways[c - L] (a prefix sum). O(K * N) per query:
// correct, and must time out on the last subtask.
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1000000007;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int q;
  cin >> q;
  while (q--) {
    int n, k, l;
    cin >> n >> k >> l;
    vector<long long> ways(n + 1, 0), next(n + 1), pre(n + 1);
    ways[0] = 1;  // no kids yet: zero candies handed out, one way
    for (int kid = 1; kid <= k; kid++) {
      long long run = 0;
      for (int c = 0; c <= n; c++) {
        run = (run + ways[c]) % MOD;
        pre[c] = run;  // pre[c] = ways[0] + ... + ways[c]
      }
      for (int c = 0; c <= n; c++) next[c] = c >= l ? pre[c - l] : 0;
      swap(ways, next);
    }
    cout << ways[n] << '\n';
  }
}
