// Naive: every step scans all N dishes for the smallest one that is not made
// yet and has no sauce left to wait for, and stops when there is none.
// O(N^2 + M): fine for N <= 5,000, times out on the last subtask (the first
// case there is a chain of 200,000 dishes).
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
  vector<char> made(n + 1, 0);
  vector<int> order;
  for (int step = 0; step < n; step++) {
    int pick = -1;
    for (int v = 1; v <= n; v++) {
      if (!made[v] && indeg[v] == 0) {
        pick = v;
        break;
      }
    }
    if (pick == -1) break;
    made[pick] = 1;
    order.push_back(pick);
    for (int v : adj[pick]) indeg[v]--;
  }
  cout << order.size() << '\n';
  for (size_t i = 0; i < order.size(); i++) cout << (i ? " " : "") << order[i];
  cout << '\n';
}
