// Naive for lp_brg02_bridge_tolls.
// A bridge can matter only if closing it alone splits the islands: test every
// bridge by rebuilding a DSU without it (O(M^2)). Join the islands over all
// other bridges into groups; the splitting bridges join the groups into a tree.
// For each job, walk that tree from u's group recording parents, then climb
// from v's group and from w's group back to u's, counting the tree edges
// stepped on (each once). Those are exactly the bridges whose closing cuts u
// from v or from w. No LCA, no distance formula. O(M^2 + Q * N): fine for
// N, M, Q <= 3,000, times out at 10^5.
#include <bits/stdc++.h>
using namespace std;

int n, m, q;
vector<int> ea, eb, par;

int findRoot(int x) {
  while (par[x] != x) {
    par[x] = par[par[x]];
    x = par[x];
  }
  return x;
}

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  cin >> n >> m >> q;
  ea.resize(m);
  eb.resize(m);
  par.resize(n + 1);
  for (int i = 0; i < m; i++) cin >> ea[i] >> eb[i];

  vector<char> splits(m, 0);
  for (int skip = 0; skip < m; skip++) {
    for (int v = 1; v <= n; v++) par[v] = v;
    for (int i = 0; i < m; i++)
      if (i != skip) par[findRoot(ea[i])] = findRoot(eb[i]);
    splits[skip] = findRoot(ea[skip]) != findRoot(eb[skip]);
  }

  for (int v = 1; v <= n; v++) par[v] = v;
  for (int i = 0; i < m; i++)
    if (!splits[i]) par[findRoot(ea[i])] = findRoot(eb[i]);
  vector<int> group(n + 1, -1);
  int k = 0;
  for (int v = 1; v <= n; v++) {
    int r = findRoot(v);
    if (group[r] == -1) group[r] = k++;
    group[v] = group[r];
  }
  vector<vector<int>> tree(k);
  for (int i = 0; i < m; i++)
    if (splits[i]) {
      tree[group[ea[i]]].push_back(group[eb[i]]);
      tree[group[eb[i]]].push_back(group[ea[i]]);
    }

  vector<int> from(k), queue_;
  vector<char> seen(k), stepped(k);
  for (int j = 0; j < q; j++) {
    int u, v, w;
    cin >> u >> v >> w;
    int root = group[u];
    fill(seen.begin(), seen.end(), 0);
    fill(stepped.begin(), stepped.end(), 0);   // stepped[x]: edge x - from[x] counted
    queue_.assign(1, root);
    seen[root] = 1;
    for (size_t h = 0; h < queue_.size(); h++) {
      int x = queue_[h];
      for (int y : tree[x])
        if (!seen[y]) {
          seen[y] = 1;
          from[y] = x;
          queue_.push_back(y);
        }
    }
    int count = 0;
    for (int x : {group[v], group[w]})
      while (x != root && !stepped[x]) {
        stepped[x] = 1;
        count++;
        x = from[x];
      }
    cout << count << '\n';
  }
}
