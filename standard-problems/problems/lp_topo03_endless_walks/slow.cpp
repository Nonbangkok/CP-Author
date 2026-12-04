// Naive: from every start hall run a fresh DFS (explicit stack, colours
// white/grey/black). Meeting a grey hall means a cycle is reachable: this start
// rides forever. Otherwise the halls it reaches form a DAG and the post-order
// gives the longest ride from the start. O(N * (N + M)): fine for N, M <= 5,000,
// times out on the last subtask.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, m;
  cin >> n >> m;
  vector<vector<int>> adj(n + 1);
  for (int i = 0; i < m; i++) {
    int a, b;
    cin >> a >> b;
    adj[a].push_back(b);
  }
  vector<int> color(n + 1), far(n + 1), idx(n + 1);
  int endless = 0, longest = -1;
  for (int s = 1; s <= n; s++) {
    fill(color.begin(), color.end(), 0);
    fill(far.begin(), far.end(), 0);
    fill(idx.begin(), idx.end(), 0);
    bool cycle = false;
    vector<int> st = {s};
    color[s] = 1;
    while (!st.empty() && !cycle) {
      int u = st.back();
      if (idx[u] < (int)adj[u].size()) {
        int v = adj[u][idx[u]++];
        if (color[v] == 1) {
          cycle = true;
        } else if (color[v] == 0) {
          color[v] = 1;
          st.push_back(v);
        } else {
          far[u] = max(far[u], far[v] + 1);
        }
      } else {
        color[u] = 2;
        st.pop_back();
        if (!st.empty()) far[st.back()] = max(far[st.back()], far[u] + 1);
      }
    }
    if (cycle)
      endless++;
    else
      longest = max(longest, far[s]);
  }
  cout << endless << ' ' << longest << '\n';
}
