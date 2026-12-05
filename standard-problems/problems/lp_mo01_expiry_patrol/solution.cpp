// Reference for lp_mo01_expiry_patrol (Expiry Patrol): sqrt decomposition
// with sorted blocks. Patrol (l, r, t) checks slot j on day t + (j - l) and
// counts the cartons with d_j < t + j - l, i.e. e_j < t - l for
// e_j = d_j - j: once the slot number is moved to the left side, every slot
// is compared with the same threshold. So the code keeps e[] (not d[]):
// srt[] holds every block's e values sorted, in the block's own index range.
// A patrol scans the two partial blocks slot by slot and binary-searches
// each full block for the number of e values < t - l. A restock finds the old
// e in its block's sorted part, overwrites it and slides the new e into
// place, O(B). A patrol costs O(B + (N / B) log B); B = 1024 is near
// sqrt(N log N) for N = 5 * 10^4, where the two parts balance.
// |e_j| < 10^9 + 5 * 10^4 and t - l > -5 * 10^4, so int is enough.
#include <bits/stdc++.h>
using namespace std;

const int MAXN = 50000;
const int B = 1024;
int e[MAXN], srt[MAXN];  // e[j] = d_j - j (j counted from 1)
int n;

// how many of srt[lo..hi-1] (sorted) are < k
int countLess(int lo, int hi, int k) {
  int base = lo;
  while (lo < hi) {
    int mid = (lo + hi) / 2;
    if (srt[mid] < k) lo = mid + 1;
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
    int d;
    cin >> d;
    e[i] = d - (i + 1);
    srt[i] = e[i];
  }
  for (int s = 0; s < n; s += B) sort(srt + s, srt + min(n, s + B));
  string out;
  while (q--) {
    int type;
    cin >> type;
    if (type == 1) {
      int i, x;
      cin >> i >> x;
      int v = x - i;  // the new e_i
      i--;
      int s = i / B * B, end = min(n, s + B);
      int p = lower_bound(srt + s, srt + end, e[i]) - srt;  // one copy of the old e
      srt[p] = v;
      while (p > s && srt[p - 1] > srt[p]) { swap(srt[p - 1], srt[p]); p--; }
      while (p + 1 < end && srt[p + 1] < srt[p]) { swap(srt[p + 1], srt[p]); p++; }
      e[i] = v;
    } else {
      int l, r, t;
      cin >> l >> r >> t;
      int k = t - l;  // expired on its check day  <=>  e_j < t - l
      l--;
      r--;
      int bl = l / B, br = r / B, res = 0;
      if (bl == br) {
        for (int j = l; j <= r; j++) res += e[j] < k;
      } else {
        for (int j = l; j < (bl + 1) * B; j++) res += e[j] < k;
        for (int b = bl + 1; b < br; b++) res += countLess(b * B, b * B + B, k);
        for (int j = br * B; j <= r; j++) res += e[j] < k;
      }
      out += to_string(res) + '\n';
    }
  }
  cout << out;
}
