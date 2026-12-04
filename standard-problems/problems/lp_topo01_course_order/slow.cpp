// Naive: every step scans all N courses for the smallest one that is not taken
// yet and has no prerequisite left. O(N^2 + M): fine for N <= 5,000, times out
// on the last subtask (the first case there is a chain of 200,000 courses).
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
    adj[a].push_back(b);
    indeg[b]++;
  }
  vector<char> taken(n + 1, 0);
  vector<int> order;
  for (int step = 0; step < n; step++) {
    int pick = -1;
    for (int v = 1; v <= n; v++) {
      if (!taken[v] && indeg[v] == 0) {
        pick = v;
        break;
      }
    }
    if (pick == -1) {
      cout << -1 << '\n';
      return 0;
    }
    taken[pick] = 1;
    order.push_back(pick);
    for (int v : adj[pick]) indeg[v]--;
  }
  for (int i = 0; i < n; i++) cout << order[i] << (i + 1 < n ? ' ' : '\n');
}
