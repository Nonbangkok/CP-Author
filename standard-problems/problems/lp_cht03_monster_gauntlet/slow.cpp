// Naive reference for lp_cht03_monster_gauntlet: the O(N^2) dp that tries
// every last weapon j for every fight i.
//   best(i) = min over j < i of g[j] + f_j * (S[i] - S[j]),  g[i] = best(i) + u_i
// with j = 0 the starting weapon (factor F, g[0] = 0, S[0] = 0).
// Fine for N <= 5,000; times out on the full cases.
#include <bits/stdc++.h>
using namespace std;

typedef long long ll;

int main() {
  int n;
  ll F;
  if (scanf("%d %lld", &n, &F) != 2) return 0;
  vector<ll> s(n + 1), f(n + 1), u(n + 1), S(n + 1, 0), g(n + 1, 0);
  for (int i = 1; i <= n; i++) scanf("%lld", &s[i]);
  for (int i = 1; i <= n; i++) scanf("%lld", &f[i]);
  for (int i = 1; i <= n; i++) scanf("%lld", &u[i]);
  for (int i = 1; i <= n; i++) S[i] = S[i - 1] + s[i];
  f[0] = F;
  ll best = 0;
  for (int i = 1; i <= n; i++) {
    best = LLONG_MAX;
    for (int j = 0; j < i; j++) best = min(best, g[j] + f[j] * (S[i] - S[j]));
    g[i] = best + u[i];
  }
  printf("%lld\n", best);
}
