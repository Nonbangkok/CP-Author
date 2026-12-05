// Naive for lp_brg01_weak_links: straight from the definitions.
// Count the parts of the whole network once with a DSU. Then for every cable,
// rebuild the DSU without that cable; it is a weak link when the parts grow.
// For every server, rebuild the DSU over the other servers without any of its
// cables; it is critical when the other servers form more parts than before
// (the server's own part is one of them unless it was alone).
// O((N + M) * (N + M)): fine for N, M <= 3,000, times out at 2 * 10^5.
#include <bits/stdc++.h>
using namespace std;

int n, m;
vector<int> ea, eb, par;

int findRoot(int x) {
  while (par[x] != x) {
    par[x] = par[par[x]];
    x = par[x];
  }
  return x;
}

// parts among the servers other than `skipServer`, using every cable except
// `skipCable` and every cable touching `skipServer`
int parts(int skipCable, int skipServer) {
  for (int v = 1; v <= n; v++) par[v] = v;
  int cnt = n - (skipServer ? 1 : 0);
  for (int i = 0; i < m; i++) {
    if (i == skipCable || ea[i] == skipServer || eb[i] == skipServer) continue;
    int a = findRoot(ea[i]), b = findRoot(eb[i]);
    if (a != b) {
      par[a] = b;
      cnt--;
    }
  }
  return cnt;
}

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  cin >> n >> m;
  ea.resize(m);
  eb.resize(m);
  par.resize(n + 1);
  vector<int> deg(n + 1, 0);
  for (int i = 0; i < m; i++) {
    cin >> ea[i] >> eb[i];
    deg[ea[i]]++;
    deg[eb[i]]++;
  }
  int base = parts(-1, 0);
  string line(m, '0');
  for (int i = 0; i < m; i++)
    if (parts(i, 0) > base) line[i] = '1';
  int count = 0;
  for (int v = 1; v <= n; v++) {
    int without = parts(-1, v);
    int expected = deg[v] == 0 ? base - 1 : base;   // a lone server just disappears
    if (without > expected) count++;
  }
  cout << line << '\n' << count << '\n';
}
