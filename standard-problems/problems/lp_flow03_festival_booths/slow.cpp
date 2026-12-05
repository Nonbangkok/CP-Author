// Slow reference for lp_flow03_festival_booths: try every set of booths.
// Each booth's tools are closed under the rules first ("a only together with
// b" adds b), as a 200-bit mask. A DFS over the booths in order either skips a
// booth (never a mandatory one) or takes it, adding the cost of the tools that
// its mask brings in and the current set lacks. 2^B leaves: fine for B <= 20,
// hopeless at B = 200.
#include <bits/stdc++.h>
using namespace std;

const int W = 4;  // 4 * 64 >= 200 tools
int B, TT, Q;
vector<long long> p, c;
vector<int> mand;
vector<array<unsigned long long, W>> clos;
long long best = LLONG_MIN;

void go(int i, array<unsigned long long, W> cur, long long value) {
  if (i == B) {
    best = max(best, value);
    return;
  }
  if (!mand[i]) go(i + 1, cur, value);
  long long add = p[i];
  for (int w = 0; w < W; w++) {
    unsigned long long fresh = clos[i][w] & ~cur[w];
    cur[w] |= fresh;
    while (fresh) {
      int b = __builtin_ctzll(fresh);
      add -= c[w * 64 + b];
      fresh &= fresh - 1;
    }
  }
  go(i + 1, cur, value + add);
}

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  cin >> B >> TT >> Q;
  p.resize(B);
  c.assign(W * 64, 0);
  mand.resize(B);
  for (auto& x : p) cin >> x;
  for (int j = 0; j < TT; j++) cin >> c[j];
  vector<vector<int>> need(B);
  for (int i = 0; i < B; i++) {
    int k;
    cin >> mand[i] >> k;
    need[i].resize(k);
    for (auto& t : need[i]) cin >> t, t--;
  }
  vector<vector<int>> req(TT);
  for (int x = 0; x < Q; x++) {
    int a, b;
    cin >> a >> b;
    req[a - 1].push_back(b - 1);
  }
  clos.assign(B, {});
  for (int i = 0; i < B; i++) {
    vector<char> seen(TT, 0);
    vector<int> st;
    for (int t : need[i])
      if (!seen[t]) seen[t] = 1, st.push_back(t);
    while (!st.empty()) {
      int t = st.back();
      st.pop_back();
      clos[i][t / 64] |= 1ULL << (t % 64);
      for (int u : req[t])
        if (!seen[u]) seen[u] = 1, st.push_back(u);
    }
  }
  go(0, {}, 0);
  cout << best << '\n';
}
