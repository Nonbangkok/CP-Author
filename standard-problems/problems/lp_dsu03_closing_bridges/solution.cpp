// Reference for lp_dsu03_closing_bridges: offline, time reversed.
// Closing bridges only splits, which a DSU cannot do; read backwards, the
// plan opens bridges, which a DSU can. Start from the city after every
// closure (all bridges never closed are joined), then walk the plan from its
// end: record the part count, then open that bridge. O((N + M) alpha(N)).
// Iterative find (two passes) + union by size.
#include <bits/stdc++.h>
using namespace std;

vector<int> parent, sz;
int parts;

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

void unite(int a, int b) {
  a = find(a);
  b = find(b);
  if (a == b) return;
  if (sz[a] < sz[b]) swap(a, b);
  parent[b] = a;
  sz[a] += sz[b];
  parts--;
}

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, m;
  cin >> n >> m;
  vector<int> eu(m + 1), ev(m + 1);
  for (int i = 1; i <= m; i++) cin >> eu[i] >> ev[i];
  int q;
  cin >> q;
  vector<int> plan(q);
  vector<char> closed(m + 1, 0);
  for (int j = 0; j < q; j++) {
    cin >> plan[j];
    closed[plan[j]] = 1;
  }
  parent.resize(n + 1);
  sz.assign(n + 1, 1);
  iota(parent.begin(), parent.end(), 0);
  parts = n;
  for (int i = 1; i <= m; i++)
    if (!closed[i]) unite(eu[i], ev[i]);
  vector<int> ans(q);
  for (int j = q - 1; j >= 0; j--) {
    ans[j] = parts;  // the city right after closure j
    unite(eu[plan[j]], ev[plan[j]]);
  }
  string out;
  for (int j = 0; j < q; j++) {
    out += to_string(ans[j]);
    out += '\n';
  }
  cout << out;
}
