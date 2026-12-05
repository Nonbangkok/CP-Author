// Naive for lp_eul03_parcel_hub: for every question walk the whole tree from u
// with an explicit stack, noting for every village which neighbour of u its
// branch starts at and adding its parcels to that branch. The answer is every
// parcel when r = u, and otherwise every parcel minus r's branch.
// O(N) per question: fine for N, Q <= 5,000, times out on a long path.
#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100001;
long long a[MAXN];
int p[MAXN], start[MAXN + 1], nb[2 * MAXN], st[MAXN], from[MAXN], branch[MAXN];
long long bsum[MAXN];  // bsum[v] = parcels of the branch of u that starts at neighbour v

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, q;
  cin >> n >> q;
  for (int i = 1; i <= n; i++) cin >> a[i];
  for (int i = 2; i <= n; i++) {
    cin >> p[i];
    start[i]++;
    start[p[i]]++;
  }
  for (int v = 1, s = 0; v <= n + 1; v++) {  // neighbours of v: nb[start[v] .. start[v + 1] - 1]
    int c = v <= n ? start[v] : 0;
    start[v] = s;
    s += c;
  }
  vector<int> fill(start, start + n + 1);
  for (int i = 2; i <= n; i++) {
    nb[fill[i]++] = p[i];
    nb[fill[p[i]]++] = i;
  }
  while (q--) {
    int type, x, y;
    cin >> type >> x >> y;
    if (type == 1) {
      a[x] = y;
      continue;
    }
    int r = x, u = y;
    long long total = a[u];  // one walk from u; every village adds to the branch it hangs on
    int top = 0;
    for (int k = start[u]; k < start[u + 1]; k++) {
      int v = nb[k];
      from[v] = u;
      branch[v] = v;
      bsum[v] = 0;
      st[top++] = v;
    }
    while (top > 0) {
      int v = st[--top];
      total += a[v];
      bsum[branch[v]] += a[v];
      for (int k = start[v]; k < start[v + 1]; k++) {
        int w = nb[k];
        if (w == from[v]) continue;
        from[w] = v;
        branch[w] = branch[v];
        st[top++] = w;
      }
    }
    cout << (r == u ? total : total - bsum[branch[r]]) << '\n';
  }
}
