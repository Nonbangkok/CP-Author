// Reference for lp_topo03_endless_walks: Kahn's algorithm on the reversed graph.
// A hall with no walkway out is a dead end; peel it, and every hall whose
// walkways out all lead to peeled halls becomes a dead end too. What is never
// peeled is exactly the halls that can reach a cycle (ride forever). In peeling
// order every walkway out of a hall leads to an already peeled hall, so the
// longest finite ride is a DP: far[u] = max(far[u], far[v] + 1) over u -> v.
// O(N + M), no recursion.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, m;
  cin >> n >> m;
  vector<vector<int>> radj(n + 1);  // radj[v] = halls with a walkway into v
  vector<int> outdeg(n + 1, 0);
  for (int i = 0; i < m; i++) {
    int a, b;
    cin >> a >> b;
    radj[b].push_back(a);
    outdeg[a]++;
  }
  vector<int> far(n + 1, 0), peeled;
  peeled.reserve(n);
  for (int v = 1; v <= n; v++)
    if (outdeg[v] == 0) peeled.push_back(v);
  for (size_t head = 0; head < peeled.size(); head++) {
    int v = peeled[head];
    for (int u : radj[v]) {
      far[u] = max(far[u], far[v] + 1);
      if (--outdeg[u] == 0) peeled.push_back(u);
    }
  }
  int longest = -1;
  for (int v : peeled) longest = max(longest, far[v]);
  cout << n - (int)peeled.size() << ' ' << longest << '\n';
}
