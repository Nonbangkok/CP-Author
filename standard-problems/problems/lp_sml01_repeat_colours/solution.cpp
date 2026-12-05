// Reference for lp_sml01_repeat_colours: small-to-large merging of colour
// counts. An iterative DFS gives a pre-order; walking it backwards, every
// employee's team is finished before its boss, and its map is poured into the
// boss's map, always the group with fewer people into the one with more (the
// containers are swapped, never copied). rep[] counts the colours whose count
// is at least 2 and only changes when a count crosses from below 2 to 2 or
// more. Every person is poured O(log N) times: O(N log^2 N) with std::map.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n;
  cin >> n;
  vector<int> c(n + 1), par(n + 1, 0);
  for (int i = 1; i <= n; i++) cin >> c[i];
  vector<vector<int>> child(n + 1);
  for (int i = 2; i <= n; i++) {
    cin >> par[i];
    child[par[i]].push_back(i);
  }
  vector<int> order;
  order.reserve(n);
  vector<int> st = {1};
  while (!st.empty()) {
    int u = st.back();
    st.pop_back();
    order.push_back(u);
    for (int v : child[u]) st.push_back(v);
  }
  vector<map<int, int>> mp(n + 1);
  vector<int> rep(n + 1, 0), people(n + 1, 1), ans(n + 1, 0);
  for (int v = 1; v <= n; v++) mp[v][c[v]] = 1;
  for (int i = n - 1; i >= 0; i--) {
    int u = order[i];
    ans[u] = rep[u];
    if (u == 1) break;
    int p = par[u];
    if (people[u] > people[p]) {
      swap(mp[u], mp[p]);
      swap(rep[u], rep[p]);
      swap(people[u], people[p]);
    }
    for (auto [col, k] : mp[u]) {
      int& x = mp[p][col];
      if (x < 2 && x + k >= 2) rep[p]++;
      x += k;
    }
    people[p] += people[u];
    map<int, int>().swap(mp[u]);
  }
  string out;
  out.reserve(7 * n);
  for (int v = 1; v <= n; v++) {
    out += to_string(ans[v]);
    out += '\n';
  }
  cout << out;
}
