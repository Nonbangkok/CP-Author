// Naive for lp_ev01_face_up_runs: walks through all 2^N up/down patterns like an
// odometer, multiplies the N probabilities of each pattern and counts its groups
// around the circle. O(2^N * N): fine for N <= 18, never ends for big N.
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1'000'000'007;

long long power(long long b, long long e) {
  long long r = 1;
  b %= MOD;
  while (e > 0) {
    if (e & 1) r = r * b % MOD;
    b = b * b % MOD;
    e >>= 1;
  }
  return r;
}

int main() {
  int n;
  scanf("%d", &n);
  vector<long long> up(n), down(n);
  for (int i = 0; i < n; i++) {
    long long p, q;
    scanf("%lld %lld", &p, &q);
    long long inv = power(q, MOD - 2);
    up[i] = p * inv % MOD;
    down[i] = (q - p) * inv % MOD;
  }
  vector<int> bit(n, 0);  // the current pattern, 1 = face up
  long long ans = 0;
  while (true) {
    long long prob = 1;
    int ups = 0, groups = 0;
    for (int i = 0; i < n; i++) {
      prob = prob * (bit[i] ? up[i] : down[i]) % MOD;
      ups += bit[i];
      if (bit[i] && !bit[(i + n - 1) % n]) groups++;
    }
    if (ups == n) groups = 1;
    ans = (ans + prob * groups) % MOD;
    int i = 0;  // next pattern: add one in binary
    while (i < n && bit[i] == 1) bit[i++] = 0;
    if (i == n) break;
    bit[i] = 1;
  }
  printf("%lld\n", ans);
}
