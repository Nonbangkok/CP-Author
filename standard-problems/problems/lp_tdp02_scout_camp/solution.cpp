// Reference for lp_tdp02_scout_camp: subtree knapsack with the size-bounded
// merge. best[v][j] (j = 1 .. min(size of v's subtree, K)) = the largest total
// of j open spots inside v's subtree that include v and keep every open spot's
// parent open; every such j is reachable, so the table has no holes. Walking a
// BFS order backwards, each spot's table is final when it is merged into its
// parent's. A merge loops only over the sizes the two tables really have (both
// capped at K): each pair of spots meets once, at their lowest common ancestor,
// so the total is O(N^2), and O(N * K) with the cap. A merged child's table is
// freed, so memory stays O(N). Sums reach 2 * 10^12: long long.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, k;
  cin >> n >> k;
  vector<long long> a(n + 1);
  for (int i = 1; i <= n; i++) cin >> a[i];
  vector<int> par(n + 1, 0);
  vector<vector<int>> children(n + 1);
  for (int i = 2; i <= n; i++) {
    cin >> par[i];
    children[par[i]].push_back(i);
  }
  vector<int> order = {1};  // parents before children (p_i may be larger than i)
  for (int i = 0; i < (int)order.size(); i++)
    for (int c : children[order[i]]) order.push_back(c);

  vector<vector<long long>> best(n + 1);
  for (int v = 1; v <= n; v++) best[v] = {0, a[v]};  // index 0 unused
  for (int i = n - 1; i >= 1; i--) {
    int c = order[i], p = par[c];
    const vector<long long> &A = best[p], &B = best[c];
    int sa = (int)A.size() - 1, sb = (int)B.size() - 1;
    vector<long long> merged(min(sa + sb, k) + 1, LLONG_MIN);
    for (int x = 1; x <= sa; x++) {
      merged[x] = max(merged[x], A[x]);  // nothing open below c
      for (int y = 1; y <= sb && x + y <= k; y++)
        merged[x + y] = max(merged[x + y], A[x] + B[y]);
    }
    best[p] = move(merged);
    vector<long long>().swap(best[c]);
  }
  cout << best[1][k] << '\n';
}
