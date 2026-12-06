// Reference for lp_flow02_mentor_match: Dinic on a four-layer network.
//   S -> mentor i            capacity c_i  (at most c_i students)
//   mentor i -> slot (i, g)  capacity 1    (at most one student of department g)
//   slot (i, g) -> student j capacity 1    for every allowed pair (i, j), g = g_j
//   student j -> T           capacity 1    (one mentor per student)
// A slot exists only for pairs (i, g) that some allowed pair uses, so there are
// at most P of them. The answer is the maximum S-T flow. Every augmenting path
// visits each point once, and the level graph is at most V levels deep, so the
// recursive DFS is fine here (paths alternate through at most R students).
#include <bits/stdc++.h>
using namespace std;

struct Edge {
  int to, cap;
};

int V, S, T;
vector<Edge> edges;
vector<vector<int>> g;
vector<int> level, it;

void addEdge(int u, int v, int c) {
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

int dfs(int u, int f) {
  if (u == T) return f;
  for (; it[u] < (int)g[u].size(); it[u]++) {
    int id = g[u][it[u]];
    int v = edges[id].to;
    if (edges[id].cap > 0 && level[v] == level[u] + 1) {
      int got = dfs(v, min(f, edges[id].cap));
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
  int L, R, G, P;
  cin >> L >> R >> G >> P;
  vector<int> c(L + 1), dept(R + 1);
  for (int i = 1; i <= L; i++) cin >> c[i];
  for (int j = 1; j <= R; j++) cin >> dept[j];
  vector<pair<int, int>> pairs(P);
  for (auto& [i, j] : pairs) cin >> i >> j;

  // points: S = 0, mentors 1..L, students L+1..L+R, T = L+R+1, slots after that
  S = 0;
  T = L + R + 1;
  vector<int> slot((size_t)(L + 1) * (G + 1), -1);
  int nextId = L + R + 2;
  for (auto [i, j] : pairs) {
    int& s = slot[(size_t)i * (G + 1) + dept[j]];
    if (s < 0) s = nextId++;
  }
  V = nextId;
  g.assign(V, {});
  level.assign(V, -1);
  it.assign(V, 0);
  for (int i = 1; i <= L; i++) addEdge(S, i, c[i]);
  for (int i = 1; i <= L; i++)
    for (int d = 1; d <= G; d++)
      if (slot[(size_t)i * (G + 1) + d] >= 0) addEdge(i, slot[(size_t)i * (G + 1) + d], 1);
  for (auto [i, j] : pairs) addEdge(slot[(size_t)i * (G + 1) + dept[j]], L + j, 1);
  for (int j = 1; j <= R; j++) addEdge(L + j, T, 1);

  int flow = 0;
  while (bfs()) {
    fill(it.begin(), it.end(), 0);
    while (int f = dfs(S, INT_MAX)) flow += f;
  }
  cout << flow << '\n';
}
