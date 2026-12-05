// Reference for lp_dsu01_island_census: DSU that keeps each group's data at
// its root. sz[r] = islands in the group, pop[r] = total population (up to
// 2 * 10^14, long long), groups = number of groups, -1 per successful merge.
// Iterative find (two passes, path compression) + union by size: a chain of
// bridges never makes the program recurse. O((N + Q) alpha(N)).
#include <bits/stdc++.h>
using namespace std;

vector<int> parent, sz;
vector<long long> pop_;

int find(int x) {
  int root = x;
  while (parent[root] != root) root = parent[root];
  while (parent[x] != root) {
    int next = parent[x];
    parent[x] = root;
    x = next;
  }
  return root;
}

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, q;
  cin >> n >> q;
  parent.resize(n + 1);
  sz.assign(n + 1, 1);
  pop_.assign(n + 1, 0);
  iota(parent.begin(), parent.end(), 0);
  for (int i = 1; i <= n; i++) cin >> pop_[i];
  int groups = n;
  string out;
  while (q--) {
    int type;
    cin >> type;
    if (type == 1) {
      int u, v;
      cin >> u >> v;
      int a = find(u), b = find(v);
      if (a == b) continue;  // already one group: nothing changes
      if (sz[a] < sz[b]) swap(a, b);
      parent[b] = a;
      sz[a] += sz[b];
      pop_[a] += pop_[b];
      groups--;
    } else if (type == 2) {
      int u;
      cin >> u;
      int r = find(u);
      out += to_string(sz[r]);
      out += ' ';
      out += to_string(pop_[r]);
      out += '\n';
    } else {
      out += to_string(groups);
      out += '\n';
    }
  }
  cout << out;
}
