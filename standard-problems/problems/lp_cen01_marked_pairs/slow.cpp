// Naive check for lp_cen01_marked_pairs: a BFS from every post u, carrying
// "a marked post is on the path from u to here" along the BFS tree. Every
// post v > u at distance exactly K whose flag is set is one pair. O(N^2).
// Adjacency in plain arrays so it stays inside the limit up to N = 5,000.
#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
int adjStart[MAXN + 1], adjList[2 * MAXN], eu[MAXN], ev[MAXN], deg[MAXN + 1],
    fillAt[MAXN + 1], dist[MAXN], q[MAXN];
char flag[MAXN], marked[MAXN];

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, k;
  cin >> n >> k;
  string mark;
  cin >> mark;
  for (int v = 1; v <= n; v++) marked[v] = (mark[v - 1] == '1');
  for (int v = 2; v <= n; v++) {
    cin >> ev[v];
    eu[v] = v;
    deg[v]++;
    deg[ev[v]]++;
  }
  for (int v = 1; v <= n; v++) adjStart[v + 1] = adjStart[v] + deg[v];
  for (int v = 1; v <= n; v++) fillAt[v] = adjStart[v];
  for (int v = 2; v <= n; v++) {
    adjList[fillAt[eu[v]]++] = ev[v];
    adjList[fillAt[ev[v]]++] = eu[v];
  }
  long long ans = 0;
  for (int u = 1; u <= n; u++) {
    for (int v = 1; v <= n; v++) dist[v] = -1;
    int cnt = 0;
    q[cnt++] = u;
    dist[u] = 0;
    flag[u] = marked[u];
    for (int i = 0; i < cnt; i++) {
      int x = q[i];
      if (x > u && dist[x] == k && flag[x]) ans++;
      for (int e = adjStart[x]; e < adjStart[x + 1]; e++) {
        int y = adjList[e];
        if (dist[y] < 0) {
          dist[y] = dist[x] + 1;
          flag[y] = flag[x] | marked[y];
          q[cnt++] = y;
        }
      }
    }
  }
  cout << ans << '\n';
}
