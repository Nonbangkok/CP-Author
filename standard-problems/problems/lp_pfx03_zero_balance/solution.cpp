// Reference for lp_pfx03_zero_balance: prefix sums + hash map. The entries
// l..r sum to S exactly when pre[r] - pre[l - 1] = S, so for each r count the
// earlier prefixes equal to pre[r] - S, O(N) expected. Prefixes reach 2 * 10^14
// and the count reaches N(N+1)/2 = 2 * 10^10: both long long.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n;
  long long s;
  cin >> n >> s;
  unordered_map<long long, int> seen;  // prefix value -> how many times so far
  seen.reserve(2 * n + 2);
  seen[0] = 1;                          // pre[0] = 0, the empty prefix
  long long pre = 0, answer = 0;
  for (int i = 0; i < n; i++) {
    long long x;
    cin >> x;
    pre += x;
    auto it = seen.find(pre - s);
    if (it != seen.end()) answer += it->second;
    seen[pre]++;
  }
  cout << answer << '\n';
}
