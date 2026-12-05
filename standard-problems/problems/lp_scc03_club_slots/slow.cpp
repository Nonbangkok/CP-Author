// Naive for lp_scc03_club_slots: try k = 1, 2, 3, ... in order and run a whole
// 2-SAT on the first k rules each time (implication graph rebuilt from
// scratch, Kosaraju with explicit stacks), stopping at the first k that
// cannot hold. O(m (n + m)) per test: fine for sum n, sum m <= 4,000, times
// out on the full limits.
#include <bits/stdc++.h>
using namespace std;

const int MAXV = 100000, MAXE = 100000;   // 2 * (sum of n), 2 * (sum of m)
int n, m;
int la[MAXE / 2], lb[MAXE / 2];             // the two literals of every rule
int fs[MAXV + 1], bs[MAXV + 1], fa[MAXE], ba[MAXE], ff[MAXV], bf[MAXV];
int nxt[MAXV], order_[MAXV], st[MAXV], comp[MAXV];
char vis[MAXV];

bool canHold(int k) {
  int V = 2 * n;
  for (int v = 0; v <= V; v++) fs[v] = bs[v] = 0;
  for (int i = 0; i < k; i++) {
    fs[(la[i] ^ 1) + 1]++;   // not-a -> b
    fs[(lb[i] ^ 1) + 1]++;   // not-b -> a
    bs[lb[i] + 1]++;
    bs[la[i] + 1]++;
  }
  for (int v = 0; v < V; v++) {
    fs[v + 1] += fs[v];
    bs[v + 1] += bs[v];
  }
  for (int v = 0; v < V; v++) {
    ff[v] = nxt[v] = fs[v];
    bf[v] = bs[v];
    vis[v] = 0;
    comp[v] = -1;
  }
  for (int i = 0; i < k; i++) {
    int a = la[i], b = lb[i];
    fa[ff[a ^ 1]++] = b;
    ba[bf[b]++] = a ^ 1;
    fa[ff[b ^ 1]++] = a;
    ba[bf[a]++] = b ^ 1;
  }

  int cnt = 0, top = 0;
  for (int s = 0; s < V; s++) {               // pass 1: finish order
    if (vis[s]) continue;
    vis[s] = 1;
    st[top++] = s;
    while (top > 0) {
      int u = st[top - 1];
      if (nxt[u] < fs[u + 1]) {
        int v = fa[nxt[u]++];
        if (!vis[v]) {
          vis[v] = 1;
          st[top++] = v;
        }
      } else {
        order_[cnt++] = u;
        top--;
      }
    }
  }
  int c = 0;
  for (int i = V - 1; i >= 0; i--) {          // pass 2: reversed edges
    int s = order_[i];
    if (comp[s] != -1) continue;
    comp[s] = c;
    st[top++] = s;
    while (top > 0) {
      int u = st[--top];
      for (int e = bs[u]; e < bs[u + 1]; e++)
        if (comp[ba[e]] == -1) {
          comp[ba[e]] = c;
          st[top++] = ba[e];
        }
    }
    c++;
  }
  for (int x = 0; x < n; x++)
    if (comp[2 * x] == comp[2 * x + 1]) return false;
  return true;
}

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int t;
  cin >> t;
  while (t--) {
    cin >> n >> m;
    for (int i = 0; i < m; i++) {
      int x, y;
      char p, q;
      cin >> x >> p >> y >> q;
      la[i] = 2 * (x - 1) + (p == 'B');
      lb[i] = 2 * (y - 1) + (q == 'B');
    }
    int k = 0;
    while (k < m && canHold(k + 1)) k++;
    cout << k << '\n';
  }
}
