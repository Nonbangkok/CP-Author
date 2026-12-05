// Reference for lp_sa01_banner_pieces: suffix array (prefix doubling with
// counting sort, O(N log N)) plus Kasai's LCP array, then one pass.
//   h[i] = LCP(suffix sa[i-1], suffix sa[i]), h[0] = h[n] = 0.
// Every distinct substring is a prefix of the suffixes in one block of the
// suffix array; count it at the first suffix of that block. The prefixes of
// suffix sa[i] that no earlier suffix has are the lengths h[i]+1 .. len_i,
// so the distinct substrings with length in [A, B] are
//   X = sum over i of |[max(h[i] + 1, A), min(len_i, B)]|.
// Such a prefix also occurs somewhere else exactly when the next suffix
// shares it, i.e. its length is at most h[i+1]:
//   Y = sum over i of |[max(h[i] + 1, A), min(h[i+1], B)]|.
// Bounds: X <= N(N+1)/2 = 2.0e10 for N = 2e5, so both sums are long long.
#include <bits/stdc++.h>
using namespace std;

typedef long long ll;

vector<int> suffixArray(const string& s, vector<int>& rk) {
  int n = s.size();
  vector<int> sa(n), tmp(n), cnt(max(n, 128) + 1, 0);
  rk.assign(n, 0);
  for (int i = 0; i < n; i++) cnt[(unsigned char)s[i]]++;
  for (int c = 1; c < 128; c++) cnt[c] += cnt[c - 1];
  for (int i = n - 1; i >= 0; i--) sa[--cnt[(unsigned char)s[i]]] = i;
  rk[sa[0]] = 0;
  for (int i = 1; i < n; i++) rk[sa[i]] = rk[sa[i - 1]] + (s[sa[i]] != s[sa[i - 1]]);
  for (int k = 1; rk[sa[n - 1]] < n - 1; k <<= 1) {
    int p = 0;
    for (int i = n - k; i < n; i++) tmp[p++] = i;        // empty second half first
    for (int i = 0; i < n; i++)
      if (sa[i] >= k) tmp[p++] = sa[i] - k;              // already in second-key order
    int classes = rk[sa[n - 1]] + 1;
    fill(cnt.begin(), cnt.begin() + classes, 0);
    for (int i = 0; i < n; i++) cnt[rk[i]]++;
    for (int c = 1; c < classes; c++) cnt[c] += cnt[c - 1];
    for (int i = n - 1; i >= 0; i--) sa[--cnt[rk[tmp[i]]]] = tmp[i];   // stable by first key
    tmp[sa[0]] = 0;
    for (int i = 1; i < n; i++) {
      int a = sa[i - 1], b = sa[i];
      int a2 = a + k < n ? rk[a + k] : -1, b2 = b + k < n ? rk[b + k] : -1;
      tmp[b] = tmp[a] + (rk[a] != rk[b] || a2 != b2);
    }
    swap(rk, tmp);
  }
  return sa;
}

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n;
  ll A, B;
  string s;
  cin >> n >> A >> B >> s;
  vector<int> rk;
  vector<int> sa = suffixArray(s, rk);
  vector<int> h(n + 1, 0);
  for (int i = 0, k = 0; i < n; i++) {                   // Kasai
    if (rk[i] == 0) { k = 0; continue; }
    int j = sa[rk[i] - 1];
    while (i + k < n && j + k < n && s[i + k] == s[j + k]) k++;
    h[rk[i]] = k;
    if (k > 0) k--;
  }
  ll X = 0, Y = 0;
  for (int i = 0; i < n; i++) {
    ll lo = max<ll>(h[i] + 1, A);
    ll len = n - sa[i];
    X += max<ll>(0, min(len, B) - lo + 1);
    Y += max<ll>(0, min<ll>(h[i + 1], B) - lo + 1);
  }
  cout << X << '\n' << Y << '\n';
}
