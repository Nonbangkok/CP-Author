// Naive for lp_eul01_lit_rooms: keep the powers and switches in plain arrays,
// and answer "3 u" by walking the whole subtree of u with an explicit stack.
// O(size of subtree) per question: fine for N, Q <= 5,000, times out on a
// long path when the questions ask about rooms near the entrance.
#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100001;
long long w[MAXN];
bool off[MAXN];
int par[MAXN], start[MAXN + 1], kids[MAXN], st[MAXN];

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, q;
  cin >> n >> q;
  for (int i = 1; i <= n; i++) cin >> w[i];
  for (int i = 2; i <= n; i++) {
    cin >> par[i];
    start[par[i]]++;
  }
  for (int v = 1, s = 0; v <= n + 1; v++) {  // children of v: kids[start[v] .. start[v + 1] - 1]
    int c = v <= n ? start[v] : 0;
    start[v] = s;
    s += c;
  }
  vector<int> fill(start, start + n + 1);
  for (int i = 2; i <= n; i++) kids[fill[par[i]]++] = i;
  while (q--) {
    int type, u;
    cin >> type >> u;
    if (type == 1) {
      cin >> w[u];
    } else if (type == 2) {
      off[u] = !off[u];
    } else {
      long long c = 0, s = 0;
      int top = 0;
      st[top++] = u;
      while (top > 0) {
        int v = st[--top];
        if (!off[v]) {
          c++;
          s += w[v];
        }
        for (int k = start[v]; k < start[v + 1]; k++) st[top++] = kids[k];
      }
      cout << c << ' ' << s << '\n';
    }
  }
}
