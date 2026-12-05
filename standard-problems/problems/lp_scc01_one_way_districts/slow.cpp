// Naive for lp_scc01_one_way_districts: reachability from every intersection.
// For each u: walk forward from u (set F) and backward from u (set B), both
// with an explicit stack. u's district is F ∩ B; u counts it once when it is
// the smallest number in it, and the district is a dead end when F is no
// bigger than the district itself. O(N (N + M)): fine for N, M <= 3,000,
// times out at 2 * 10^5.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, m;
  cin >> n >> m;
  vector<int> ea(m), eb(m);
  for (int i = 0; i < m; i++) cin >> ea[i] >> eb[i];
  auto csr = [&](const vector<int>& from, const vector<int>& to, vector<int>& start, vector<int>& adj) {
    start.assign(n + 2, 0);
    adj.assign(max(m, 1), 0);
    for (int i = 0; i < m; i++) start[from[i] + 1]++;
    for (int v = 1; v <= n + 1; v++) start[v] += start[v - 1];
    vector<int> fill(start.begin(), start.end());
    for (int i = 0; i < m; i++) adj[fill[from[i]]++] = to[i];
  };
  vector<int> fs, fa, bs, ba;
  csr(ea, eb, fs, fa);
  csr(eb, ea, bs, ba);

  vector<int> inF(n + 1, 0), inB(n + 1, 0), st(n + 1);
  int districts = 0, largest = 0, deadEnds = 0;
  for (int u = 1; u <= n; u++) {
    auto walk = [&](const vector<int>& start, const vector<int>& adj, vector<int>& mark) {
      int top = 0, cnt = 1;
      mark[u] = u;
      st[top++] = u;
      while (top > 0) {
        int x = st[--top];
        for (int k = start[x]; k < start[x + 1]; k++) {
          int y = adj[k];
          if (mark[y] != u) {
            mark[y] = u;
            st[top++] = y;
            cnt++;
          }
        }
      }
      return cnt;
    };
    int fcnt = walk(fs, fa, inF);
    walk(bs, ba, inB);
    int size = 0, smallest = n + 1;
    for (int v = 1; v <= n; v++)
      if (inF[v] == u && inB[v] == u) {
        size++;
        smallest = min(smallest, v);
      }
    if (smallest != u) continue;
    districts++;
    largest = max(largest, size);
    if (fcnt == size) deadEnds++;
  }
  cout << districts << ' ' << largest << ' ' << deadEnds << '\n';
}
