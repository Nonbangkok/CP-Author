// Naive O(N^2): from every start, extend to the right and keep the running sum.
// Correct, and must time out on the last subtask.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n;
  long long s;
  cin >> n >> s;
  vector<long long> a(n);
  for (long long &x : a) cin >> x;
  long long answer = 0;
  for (int l = 0; l < n; l++) {
    long long sum = 0;
    for (int r = l; r < n; r++) {
      sum += a[r];
      if (sum == s) answer++;
    }
  }
  cout << answer << '\n';
}
