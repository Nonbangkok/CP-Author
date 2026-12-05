// Reference for lp_mo01_shelf_check (Shelf Check): sqrt decomposition with
// sorted blocks. Slots are cut into blocks of B; srt[] holds every block's
// expiry days sorted, in the block's own index range. A check scans the two
// partial blocks slot by slot and binary-searches each full block for the
// number of days <= k. A replacement finds the old day in its block's sorted
// part, overwrites it and slides the new day into place, O(B).
// A check costs O(B + (N / B) log B); B = 1024 is near sqrt(N log N) for
// N = 5 * 10^4, where the two parts balance.
#include <bits/stdc++.h>
using namespace std;

const int MAXN = 50000;
const int B = 1024;
int a[MAXN], srt[MAXN];
int n;

// how many of srt[lo..hi-1] (sorted) are <= k
int countLE(int lo, int hi, int k) {
  int base = lo;
  while (lo < hi) {
    int mid = (lo + hi) / 2;
    if (srt[mid] <= k) lo = mid + 1;
    else hi = mid;
  }
  return lo - base;
}

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int q;
  cin >> n >> q;
  for (int i = 0; i < n; i++) {
    cin >> a[i];
    srt[i] = a[i];
  }
  for (int s = 0; s < n; s += B) sort(srt + s, srt + min(n, s + B));
  string out;
  while (q--) {
    int type;
    cin >> type;
    if (type == 1) {
      int i, x;
      cin >> i >> x;
      i--;
      int s = i / B * B, e = min(n, s + B);
      int p = lower_bound(srt + s, srt + e, a[i]) - srt;  // one copy of the old day
      srt[p] = x;
      while (p > s && srt[p - 1] > srt[p]) { swap(srt[p - 1], srt[p]); p--; }
      while (p + 1 < e && srt[p + 1] < srt[p]) { swap(srt[p + 1], srt[p]); p++; }
      a[i] = x;
    } else {
      int l, r, k;
      cin >> l >> r >> k;
      l--;
      r--;
      int bl = l / B, br = r / B, res = 0;
      if (bl == br) {
        for (int j = l; j <= r; j++) res += a[j] <= k;
      } else {
        for (int j = l; j < (bl + 1) * B; j++) res += a[j] <= k;
        for (int b = bl + 1; b < br; b++) res += countLE(b * B, b * B + B, k);
        for (int j = br * B; j <= r; j++) res += a[j] <= k;
      }
      out += to_string(res) + '\n';
    }
  }
  cout << out;
}
