// Reference for lp_topo01_course_order: Kahn's algorithm with a min-heap.
// Every step takes the smallest course whose prerequisites are all done; the
// courses that can come first are exactly the ones with in-degree 0, so this
// greedy builds the lexicographically smallest order. Fewer than N courses
// taken means a cycle: print -1. O((N + M) log N), no recursion.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, m;
  cin >> n >> m;
  vector<vector<int>> adj(n + 1);
  vector<int> indeg(n + 1, 0);
  for (int i = 0; i < m; i++) {
    int a, b;
    cin >> a >> b;
    adj[a].push_back(b);  // a before b
    indeg[b]++;
  }
  priority_queue<int, vector<int>, greater<int>> ready;
  for (int v = 1; v <= n; v++)
    if (indeg[v] == 0) ready.push(v);
  vector<int> order;
  order.reserve(n);
  while (!ready.empty()) {
    int u = ready.top();
    ready.pop();
    order.push_back(u);
    for (int v : adj[u])
      if (--indeg[v] == 0) ready.push(v);
  }
  if ((int)order.size() < n) {
    cout << -1 << '\n';
    return 0;
  }
  string out;
  for (int i = 0; i < n; i++) {
    out += to_string(order[i]);
    out += i + 1 < n ? ' ' : '\n';
  }
  cout << out;
}
