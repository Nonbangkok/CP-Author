// Reference for lp_cht03_monster_gauntlet: dp over "the last weapon taken"
// with a Li Chao tree.
// S[i] = s_1 + ... + s_i. If weapon j (j = 0 is the starting one, factor F,
// taken "at" S[0] = 0) is in hand from fight j + 1 to fight i, those fights
// cost f_j * (S[i] - S[j]). So with
//   best(i) = min over j < i of  g[j] + f_j * (S[i] - S[j]),
//   g[i]    = best(i) + u_i      (fight i, then pay for weapon i),
// the answer is best(N) (taking weapon N would only add u_N >= 0).
// Every j is the line  slope f_j, intercept g[j] - f_j S[j],  queried at
// x = S[i]. Slopes come in any order (f is arbitrary) and S goes up and down
// (healing monsters have s < 0), so neither a monotone deque nor a moving
// pointer works: a Li Chao tree over the sorted distinct values of S[1..N]
// answers each query in O(log N). The descent is a loop.
// Bounds: |S| <= 10^5 * 10^5 = 10^10, f <= 10^5, so |f S| <= 10^15 and
// |g| <= 10^15 + 10^5 * 10^10 = 2 * 10^15; every line value stays below
// 4 * 10^15 in long long.
#include <bits/stdc++.h>
using namespace std;

typedef long long ll;

struct Line {
  ll m, b;
  ll at(ll x) const { return m * x + b; }
};

int K;
vector<ll> xs;            // sorted distinct query points
vector<Line> tr;
vector<char> has;

void add(Line ln) {
  int v = 1, l = 0, r = K - 1;
  while (true) {
    if (!has[v]) { tr[v] = ln; has[v] = 1; return; }
    int m = (l + r) / 2;
    bool winL = ln.at(xs[l]) < tr[v].at(xs[l]);
    bool winM = ln.at(xs[m]) < tr[v].at(xs[m]);
    if (winM) swap(ln, tr[v]);                 // tr[v] now wins at xs[m]
    if (l == r) return;
    if (winL != winM) { v = 2 * v; r = m; }    // the loser can only win left of m
    else { v = 2 * v + 1; l = m + 1; }         // ... or only right of m
  }
}

ll query(int idx) {
  int v = 1, l = 0, r = K - 1;
  ll best = LLONG_MAX;
  while (true) {
    if (has[v]) best = min(best, tr[v].at(xs[idx]));
    if (l == r) return best;
    int m = (l + r) / 2;
    if (idx <= m) { v = 2 * v; r = m; }
    else { v = 2 * v + 1; l = m + 1; }
  }
}

int main() {
  int n;
  ll F;
  if (scanf("%d %lld", &n, &F) != 2) return 0;
  vector<ll> s(n + 1), f(n + 1), u(n + 1), S(n + 1, 0);
  for (int i = 1; i <= n; i++) scanf("%lld", &s[i]);
  for (int i = 1; i <= n; i++) scanf("%lld", &f[i]);
  for (int i = 1; i <= n; i++) scanf("%lld", &u[i]);
  for (int i = 1; i <= n; i++) S[i] = S[i - 1] + s[i];
  xs.assign(S.begin() + 1, S.end());
  sort(xs.begin(), xs.end());
  xs.erase(unique(xs.begin(), xs.end()), xs.end());
  K = xs.size();
  tr.assign(4 * K, Line{0, 0});
  has.assign(4 * K, 0);
  add({F, 0});                                 // the starting weapon, j = 0
  ll best = 0;
  for (int i = 1; i <= n; i++) {
    int idx = lower_bound(xs.begin(), xs.end(), S[i]) - xs.begin();
    best = query(idx);
    if (i < n) add({f[i], best + u[i] - f[i] * S[i]});
  }
  printf("%lld\n", best);
}
