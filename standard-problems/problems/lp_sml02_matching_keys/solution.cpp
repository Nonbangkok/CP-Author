// Reference for lp_sml02_matching_keys: small-to-large merging of key counts.
// An iterative DFS gives a pre-order; walking it backwards, every school is
// finished before its master, then its map is poured into the master's map,
// always the group with fewer locksmiths into the one with more (containers
// swapped, never copied). Before pouring, every key k of the poured map is
// matched against K - k in the other map: those are exactly the pairs with one
// key on each side. Matching runs over the whole small map first and only then
// are its keys added, so pairs inside the small map are not counted again.
// ans[u] = sum of the children's answers + the cross pairs met at u.
// O(N log^2 N) with std::map; the counts need 64 bits.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n;
  long long K;
  cin >> n >> K;
  vector<long long> key(n + 1);
  vector<int> par(n + 1, 0);
  for (int i = 1; i <= n; i++) cin >> key[i];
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
  vector<map<long long, int>> mp(n + 1);
  vector<int> people(n + 1, 1);
  vector<long long> ans(n + 1, 0);
  for (int v = 1; v <= n; v++) mp[v][key[v]] = 1;
  for (int i = n - 1; i >= 1; i--) {
    int u = order[i], p = par[u];
    long long cross = 0;
    if (people[u] > people[p]) {
      swap(mp[u], mp[p]);
      swap(people[u], people[p]);
    }
    for (auto [k, c] : mp[u]) {
      auto it = mp[p].find(K - k);
      if (it != mp[p].end()) cross += (long long)c * it->second;
    }
    for (auto [k, c] : mp[u]) mp[p][k] += c;
    people[p] += people[u];
    ans[p] += ans[u] + cross;
    map<long long, int>().swap(mp[u]);
  }
  string out;
  out.reserve(11 * n);
  for (int v = 1; v <= n; v++) {
    out += to_string(ans[v]);
    out += '\n';
  }
  cout << out;
}
