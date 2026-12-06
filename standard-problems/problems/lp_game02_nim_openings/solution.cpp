// Reference for lp_game02_nim_openings: a winning first move must leave XOR 0,
// so pile i can open the game only by becoming a_i ^ X, which is smaller than
// a_i exactly when a_i has the top bit of X. Keep X and, for every bit, how
// many piles have it: each update is O(30), each answer O(1).
#include <bits/stdc++.h>
using namespace std;

const int BITS = 30;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, q;
  cin >> n >> q;
  vector<int> a(n + 1);
  array<int, BITS> cnt{};
  int x = 0;
  auto add = [&](int v, int sign) {
    for (int b = 0; b < BITS; b++)
      if (v >> b & 1) cnt[b] += sign;
  };
  for (int i = 1; i <= n; i++) {
    cin >> a[i];
    x ^= a[i];
    add(a[i], +1);
  }
  auto answer = [&]() { return x == 0 ? 0 : cnt[31 - __builtin_clz(x)]; };
  string out;
  out += to_string(answer()) + '\n';
  while (q--) {
    int i, v;
    cin >> i >> v;
    x ^= a[i] ^ v;
    add(a[i], -1);
    add(v, +1);
    a[i] = v;
    out += to_string(answer()) + '\n';
  }
  cout << out;
}
