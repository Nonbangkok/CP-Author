// Naive for lp_sml01_repeat_colours: compress the colours, then for every
// employee walk the whole team with an explicit stack, counting colours in a
// plain array, then reset the counts of the people it visited. O(N^2) on a long chain
// of command: fine for N <= 5,000, times out at N = 10^5.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n;
  cin >> n;
  vector<int> c(n + 1), par(n + 1, 0);
  for (int i = 1; i <= n; i++) cin >> c[i];
  vector<int> vals(c.begin() + 1, c.end());
  sort(vals.begin(), vals.end());
  vals.erase(unique(vals.begin(), vals.end()), vals.end());
  for (int i = 1; i <= n; i++) c[i] = lower_bound(vals.begin(), vals.end(), c[i]) - vals.begin();
  vector<int> start(n + 2, 0), kids(max(n - 1, 1));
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
  vector<int> cnt(vals.size(), 0), st(n), seen;
  seen.reserve(n);
  for (int u = 1; u <= n; u++) {
    int rep = 0, top = 0;
    seen.clear();
    st[top++] = u;
    while (top > 0) {
      int v = st[--top];
      seen.push_back(v);
      if (++cnt[c[v]] == 2) rep++;
      for (int k = start[v]; k < start[v + 1]; k++) st[top++] = kids[k];
    }
    for (int v : seen) cnt[c[v]] = 0;
    cout << rep << '\n';
  }
}
