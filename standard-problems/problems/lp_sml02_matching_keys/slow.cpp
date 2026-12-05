// Naive for lp_sml02_matching_keys: compress the keys and give each its
// partner K - key (or -1). Then for every master walk the whole school with an
// explicit stack: each locksmith first pairs with the partners already seen,
// then is counted. The counts are reset from the list of people visited.
// O(N^2) on a long line of apprentices: fine for N <= 5,000, times out at
// N = 10^5.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n;
  long long K;
  cin >> n >> K;
  vector<long long> key(n + 1);
  for (int i = 1; i <= n; i++) cin >> key[i];
  vector<long long> vals(key.begin() + 1, key.end());
  sort(vals.begin(), vals.end());
  vals.erase(unique(vals.begin(), vals.end()), vals.end());
  int m = vals.size();
  vector<int> id(n + 1), partner(m, -1);
  for (int i = 1; i <= n; i++) id[i] = lower_bound(vals.begin(), vals.end(), key[i]) - vals.begin();
  for (int j = 0; j < m; j++) {
    auto it = lower_bound(vals.begin(), vals.end(), K - vals[j]);
    if (it != vals.end() && *it == K - vals[j]) partner[j] = it - vals.begin();
  }
  vector<int> par(n + 1, 0), start(n + 2, 0), kids(max(n - 1, 1));
  for (int i = 2; i <= n; i++) {
    cin >> par[i];
    start[par[i]]++;
  }
  for (int v = 1, s = 0; v <= n + 1; v++) {  // children of v: kids[start[v] .. start[v + 1] - 1]
    int k = v <= n ? start[v] : 0;
    start[v] = s;
    s += k;
  }
  vector<int> fill(start.begin(), start.end());
  for (int i = 2; i <= n; i++) kids[fill[par[i]]++] = i;
  vector<long long> cnt(m, 0);
  vector<int> st(n), seen;
  seen.reserve(n);
  for (int u = 1; u <= n; u++) {
    long long pairs = 0;
    int top = 0;
    seen.clear();
    st[top++] = u;
    while (top > 0) {
      int v = st[--top];
      seen.push_back(v);
      if (partner[id[v]] >= 0) pairs += cnt[partner[id[v]]];
      cnt[id[v]]++;
      for (int k = start[v]; k < start[v + 1]; k++) st[top++] = kids[k];
    }
    for (int v : seen) cnt[id[v]] = 0;
    cout << pairs << '\n';
  }
}
