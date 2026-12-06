// Reference for lp_flow01_water_network: Dinic on a split graph.
//   Junction v becomes two points, in(v) = v and out(v) = v + N, joined by an
//   edge of capacity w_v, so every drop that passes junction v uses w_v once.
//   A pipe u -> v is out(u) -> in(v). The super source S feeds in(x) of every
//   pump with its output a; out(y) of every house drains to the super sink T
//   with its demand d. The answer is the maximum S-T flow, in 64-bit.
// The blocking DFS is recursive: it only walks from level k to level k + 1,
// so it is at most (number of levels) <= 2N + 2 = 1002 calls deep.
#include <bits/stdc++.h>
using namespace std;

struct Edge {
  int to;
  long long cap;
};

int V, S, T;
vector<Edge> edges;
vector<vector<int>> g;
vector<int> level, it;

void addEdge(int u, int v, long long c) {
  g[u].push_back(edges.size());
  edges.push_back({v, c});
  g[v].push_back(edges.size());
  edges.push_back({u, 0});
}

bool bfs() {
  fill(level.begin(), level.end(), -1);
  queue<int> q;
  level[S] = 0;
  q.push(S);
  while (!q.empty()) {
    int u = q.front();
    q.pop();
    for (int id : g[u])
      if (edges[id].cap > 0 && level[edges[id].to] < 0) {
        level[edges[id].to] = level[u] + 1;
        q.push(edges[id].to);
      }
  }
  return level[T] >= 0;
}

long long dfs(int u, long long f) {
  if (u == T) return f;
  for (; it[u] < (int)g[u].size(); it[u]++) {
    int id = g[u][it[u]];
    int v = edges[id].to;
    if (edges[id].cap > 0 && level[v] == level[u] + 1) {
      long long got = dfs(v, min(f, edges[id].cap));
      if (got > 0) {
        edges[id].cap -= got;
        edges[id ^ 1].cap += got;
        return got;
      }
    }
  }
  return 0;
}

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, m, k, h;
  cin >> n >> m >> k >> h;
  V = 2 * n + 2;
  S = 0;
  T = 2 * n + 1;
  g.assign(V, {});
  level.assign(V, -1);
  it.assign(V, 0);
  for (int v = 1; v <= n; v++) {
    long long w;
    cin >> w;
    addEdge(v, v + n, w);
  }
  for (int i = 0; i < k; i++) {
    int x;
    long long a;
    cin >> x >> a;
    addEdge(S, x, a);
  }
  for (int i = 0; i < h; i++) {
    int y;
    long long d;
    cin >> y >> d;
    addEdge(y + n, T, d);
  }
  for (int i = 0; i < m; i++) {
    int u, v;
    long long c;
    cin >> u >> v >> c;
    addEdge(u + n, v, c);
  }
  const long long INF = LLONG_MAX;
  long long flow = 0;
  while (bfs()) {
    fill(it.begin(), it.end(), 0);
    while (long long f = dfs(S, INF)) flow += f;
  }
  cout << flow << '\n';
}
