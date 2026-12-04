// Reference for lp_dsu02_height_notes: weighted DSU.
// diff[x] = h[x] - h[parent[x]]; after find(x), parent[x] is the root and
// diff[x] = h[x] - h[root]. A note "h[v] - h[u] = w" inside one group is
// checked against diff[v] - diff[u]; across two groups it hangs one root under
// the other with the weight that makes the note true. Differences reach about
// 2 * 10^14 (long long). Iterative find (two passes), union by size.
#include <bits/stdc++.h>
using namespace std;

vector<int> parent, sz;
vector<long long> diff;

int find(int x) {
  int root = x;
  long long d = 0;  // h[x] - h[root], summed on the way up
  while (parent[root] != root) {
    d += diff[root];
    root = parent[root];
  }
  while (x != root) {  // second pass: point every node at the root
    int next = parent[x];
    long long dn = d - diff[x];  // h[next] - h[root]
    diff[x] = d;
    parent[x] = root;
    x = next;
    d = dn;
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
  diff.assign(n + 1, 0);
  iota(parent.begin(), parent.end(), 0);
  string out;
  while (q--) {
    int type, u, v;
    cin >> type >> u >> v;
    int a = find(u), b = find(v);
    if (type == 1) {
      long long w;
      cin >> w;
      if (a == b) {
        if (diff[v] - diff[u] != w) out += "CONFLICT\n";  // ignored, not recorded
        continue;
      }
      // h[b] - h[a] = (h[v] - diff[v]) - (h[u] - diff[u]) = w - diff[v] + diff[u]
      long long rootDiff = w - diff[v] + diff[u];
      if (sz[a] < sz[b]) {
        parent[a] = b;
        diff[a] = -rootDiff;
        sz[b] += sz[a];
      } else {
        parent[b] = a;
        diff[b] = rootDiff;
        sz[a] += sz[b];
      }
    } else {
      if (a != b)
        out += "UNKNOWN\n";
      else
        out += to_string(diff[v] - diff[u]) + '\n';
    }
  }
  cout << out;
}
