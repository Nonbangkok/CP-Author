// Reference for lp_brg01_weak_links: low-link in one iterative DFS (no
// recursion, the network can be one 200,000-long chain or cycle).
// tin[u] = when the DFS first reaches u, low[u] = the smallest tin that u's
// subtree reaches with one non-tree cable. The DFS skips only the cable it
// came in on (by cable number, not by the parent server), so a second cable
// between the same two servers counts as a way back up.
//   cable (p, u) of the tree is a weak link  <=>  low[u] >  tin[p]
//   non-root p is critical                   <=>  some child u has low[u] >= tin[p]
//   a DFS root is critical                   <=>  it has two or more children
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, m;
  cin >> n >> m;
  vector<int> ea(m), eb(m), start(n + 2, 0);
  for (int i = 0; i < m; i++) {
    cin >> ea[i] >> eb[i];
    start[ea[i] + 1]++;
    start[eb[i] + 1]++;
  }
  for (int v = 1; v <= n + 1; v++) start[v] += start[v - 1];
  vector<int> to(2 * m), id(2 * m), fill(start.begin(), start.end());
  for (int i = 0; i < m; i++) {
    to[fill[ea[i]]] = eb[i], id[fill[ea[i]]++] = i;
    to[fill[eb[i]]] = ea[i], id[fill[eb[i]]++] = i;
  }

  vector<int> tin(n + 1, 0), low(n + 1, 0), pe(n + 1, -1), it(n + 1, 0), st;
  vector<char> weak(m, '0'), critical(n + 1, 0);
  int timer = 0;
  st.reserve(n);
  for (int s = 1; s <= n; s++) {
    if (tin[s]) continue;
    tin[s] = low[s] = ++timer;
    it[s] = start[s];
    st.push_back(s);
    int rootChildren = 0;
    while (!st.empty()) {
      int u = st.back();
      if (it[u] < start[u + 1]) {
        int k = it[u]++;
        int v = to[k];
        if (id[k] == pe[u]) continue;           // the cable we came in on
        if (!tin[v]) {
          tin[v] = low[v] = ++timer;
          pe[v] = id[k];
          it[v] = start[v];
          st.push_back(v);
        } else {
          low[u] = min(low[u], tin[v]);
        }
      } else {
        st.pop_back();
        if (st.empty()) break;
        int p = st.back();
        low[p] = min(low[p], low[u]);
        if (low[u] > tin[p]) weak[pe[u]] = '1';
        if (p == s) rootChildren++;
        else if (low[u] >= tin[p]) critical[p] = 1;
      }
    }
    if (rootChildren >= 2) critical[s] = 1;
  }

  int count = 0;
  for (int v = 1; v <= n; v++) count += critical[v];
  string line(weak.begin(), weak.end());
  cout << line << '\n' << count << '\n';
}
