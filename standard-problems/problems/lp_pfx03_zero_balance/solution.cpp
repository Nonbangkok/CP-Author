// Reference for lp_pfx03_zero_balance: prefix sums + hash map, inserted lazily.
// The entries l..r sum to S exactly when pre[r] - pre[l - 1] = S, and the block
// is long enough when (l - 1) <= r - L. So when the scan reaches r, pre[r - L]
// joins the map first (the earlier ones are already in), and then the answer
// grows by the number of stored prefixes equal to pre[r] - S. O(N) expected.
// Prefixes reach 2 * 10^14 and the count reaches N(N+1)/2 = 2 * 10^10: long long.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, len;
  long long s;
  cin >> n >> len >> s;
  vector<long long> pre(n + 1, 0);
  for (int i = 1; i <= n; i++) {
    long long x;
    cin >> x;
    pre[i] = pre[i - 1] + x;
  }
  unordered_map<long long, int> seen;  // prefix value -> how many usable starts
  seen.reserve(2 * n + 2);
  long long answer = 0;
  for (int r = len; r <= n; r++) {
    seen[pre[r - len]]++;               // start l - 1 = r - L just became far enough
    auto it = seen.find(pre[r] - s);
    if (it != seen.end()) answer += it->second;
  }
  cout << answer << '\n';
}
