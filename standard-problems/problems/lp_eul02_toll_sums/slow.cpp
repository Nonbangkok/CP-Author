// Naive for lp_eul02_toll_sums: root the tree at 1 once (parent and depth),
// keep the tolls in an array, raise a district by walking the whole subtree,
// and answer "2 u v" by climbing from the deeper end one road at a time until
// both ends meet, adding every toll on the way. O(path length) per question
// and O(district size) per raise: fine for N, Q <= 5,000, times out on a long
// path when the questions join far-apart towns.
#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100001;
long long w[MAXN];
int par[MAXN], depth_[MAXN];

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, q;
  cin >> n >> q;
  for (int i = 1; i <= n; i++) cin >> w[i];
  vector<vector<int>> adj(n + 1);
  for (int i = 2; i <= n; i++) {
    int p;
    cin >> p;
    adj[i].push_back(p);
    adj[p].push_back(i);
  }
  vector<int> st = {1};
  while (!st.empty()) {
    int u = st.back();
    st.pop_back();
    for (int v : adj[u])
      if (v != par[u]) {
        par[v] = u;
        depth_[v] = depth_[u] + 1;
        st.push_back(v);
      }
  }
  while (q--) {
    int type, u, v;
    cin >> type >> u >> v;
    if (type == 1) {
      w[u] = v;
    } else if (type == 3) {
      st.assign(1, u);
      while (!st.empty()) {
        int x = st.back();
        st.pop_back();
        w[x] += v;
        for (int y : adj[x])
          if (y != par[x]) st.push_back(y);
      }
    } else {
      long long s = 0;
      while (u != v) {
        if (depth_[u] < depth_[v]) swap(u, v);
        s += w[u];
        u = par[u];
      }
      cout << s + w[u] << '\n';
    }
  }
}
