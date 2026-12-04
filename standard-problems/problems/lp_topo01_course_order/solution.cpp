// Reference for lp_topo01_course_order (Kitchen Order): Kahn's algorithm with a
// min-heap. Every step takes the smallest dish whose sauces are all ready; the
// dishes that can come first are exactly the ones with in-degree 0, so this
// greedy builds the lexicographically smallest order. A dish on a cycle, or one
// a cycle leads to, never reaches in-degree 0 and is left out: the heap simply
// runs dry, and whatever came out is the answer (no check against N). Line 2 is
// empty when nothing can be made. O((N + M) log N), no recursion.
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
  string out = to_string(order.size()) + '\n';
  for (size_t i = 0; i < order.size(); i++) {
    if (i) out += ' ';
    out += to_string(order[i]);
  }
  out += '\n';
  cout << out;
}
