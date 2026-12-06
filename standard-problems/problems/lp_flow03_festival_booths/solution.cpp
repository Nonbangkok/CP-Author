// Reference for lp_flow03_festival_booths: maximum-weight closure as a min cut.
//   S -> booth i   capacity p_i  (INF when the booth is mandatory)
//   booth i -> tool t   INF       for every tool the booth needs
//   tool a -> tool b    INF       for every rule "a only together with b"
//   tool j -> T    capacity c_j
// After the cut, the S side is the plan: chosen booths and bought tools. A
// finite cut never crosses an INF edge, so a chosen booth has its tools, a
// bought tool has its required tools, and a mandatory booth is chosen. The cut
// pays p_i for every booth left out and c_j for every tool bought, so
//   answer = (sum of all p_i) - (minimum cut).
// INF = sum p + sum c + 1 is larger than any finite cut (choosing only the
// mandatory booths is always possible) and never overflows: no sum of INFs is
// ever formed. Values reach 4 * 10^11, so everything is 64-bit.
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
  int B, TT, Q;
  cin >> B >> TT >> Q;
  vector<long long> p(B + 1), c(TT + 1);
  long long sumP = 0, sumC = 0;
  for (int i = 1; i <= B; i++) cin >> p[i], sumP += p[i];
  for (int j = 1; j <= TT; j++) cin >> c[j], sumC += c[j];
  const long long INF = sumP + sumC + 1;

  // points: S = 0, booths 1..B, tools B+1..B+TT, T = B+TT+1
  V = B + TT + 2;
  S = 0;
  T = B + TT + 1;
  g.assign(V, {});
  level.assign(V, -1);
  it.assign(V, 0);
  for (int i = 1; i <= B; i++) {
    int mandatory, k;
    cin >> mandatory >> k;
    addEdge(S, i, mandatory ? INF : p[i]);
    for (int x = 0; x < k; x++) {
      int t;
      cin >> t;
      addEdge(i, B + t, INF);
    }
  }
  for (int j = 1; j <= TT; j++) addEdge(B + j, T, c[j]);
  for (int x = 0; x < Q; x++) {
    int a, b;
    cin >> a >> b;
    addEdge(B + a, B + b, INF);
  }

  long long cut = 0;
  while (bfs()) {
    fill(it.begin(), it.end(), 0);
    while (long long f = dfs(S, INF)) cut += f;
  }
  cout << sumP - cut << '\n';
}
