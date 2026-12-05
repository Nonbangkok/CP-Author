// Naive for lp_pst01_save_slots: keep only the change (slot, power) and the
// parent of every save. A query on save v walks the chain of changes from v
// back to save 0, takes the newest change of each slot in [l, r] (a stamp per
// slot), then scans [l, r]. O(depth + length) per query, so O(Q * (Q + N))
// in all: fine while N, Q <= 5,000, times out on the last subtask (its first
// case is a long chain of saves queried over long ranges).
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, q;
  cin >> n >> q;
  vector<int> a(n + 1);
  for (int i = 1; i <= n; i++) cin >> a[i];
  vector<int> parent = {-1}, slot = {0}, power = {0};
  vector<int> val(n + 1), stamp(n + 1, -1);
  long long z = 0;
  for (int j = 0; j < q; j++) {
    long long t, p1, p2, p3;
    cin >> t >> p1 >> p2 >> p3;
    int v = (int)((p1 ^ z) % (long long)parent.size());
    if (t == 1) {
      parent.push_back(v);
      slot.push_back((int)(p2 ^ z));
      power.push_back((int)(p3 ^ z));
    } else {
      int l = (int)(p2 ^ z), r = (int)(p3 ^ z);
      for (int u = v; u > 0; u = parent[u]) {
        if (l <= slot[u] && slot[u] <= r && stamp[slot[u]] != j) {
          stamp[slot[u]] = j;
          val[slot[u]] = power[u];
        }
      }
      int best = 0, count = 0;
      for (int i = l; i <= r; i++) {
        int x = stamp[i] == j ? val[i] : a[i];
        if (x > best) {
          best = x;
          count = 1;
        } else if (x == best) {
          count++;
        }
      }
      cout << best << ' ' << count << '\n';
      z = best + count;
    }
  }
}
