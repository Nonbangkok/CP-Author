// Reference for lp_sa02_echo_phrase: suffix array (prefix doubling with
// counting sort) + Kasai's LCP array + one monotone stack, O(N log N).
//   h[i] = LCP(suffix sa[i-1], suffix sa[i]) for 1 <= i < n.
// A substring of length L occurs at least K times exactly when K suffixes
// that are adjacent in the suffix array all share their first L letters,
// i.e. some K - 1 consecutive h values are all >= L. For every value v the
// stack finds the maximal run of h values >= v around it (the run where v is
// the minimum): that run covers c = run length + 1 suffixes, so a substring
// of length v occurs c times and best[c] >= v. A string occurring c times
// also occurs K <= c times, so ans[K] = max(best[K], ..., best[n]).
// K = 1: the whole string, ans[1] = n.
#include <bits/stdc++.h>
using namespace std;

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
  string s;
  cin >> n >> s;
  vector<int> rk;
  vector<int> sa = suffixArray(s, rk);
  vector<int> h(n + 1, 0);                               // h[n] = 0 closes every run
  for (int i = 0, k = 0; i < n; i++) {                   // Kasai
    if (rk[i] == 0) { k = 0; continue; }
    int j = sa[rk[i] - 1];
    while (i + k < n && j + k < n && s[i + k] == s[j + k]) k++;
    h[rk[i]] = k;
    if (k > 0) k--;
  }
  vector<int> best(n + 2, 0);
  best[1] = n;
  vector<pair<int, int>> st;                             // (height, first h index of its run)
  for (int i = 1; i <= n; i++) {
    int start = i;
    while (!st.empty() && st.back().first >= h[i]) {
      auto [height, from] = st.back();
      st.pop_back();
      int c = i - from + 1;                              // suffixes sa[from-1 .. i-1]
      best[c] = max(best[c], height);
      start = from;
    }
    st.push_back({h[i], start});
  }
  for (int K = n - 1; K >= 1; K--) best[K] = max(best[K], best[K + 1]);
  for (int K = 1; K <= n; K++) cout << best[K] << (K < n ? ' ' : '\n');
}
