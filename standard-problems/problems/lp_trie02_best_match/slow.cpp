// Naive for lp_trie02_best_match: for every query, compare it letter by
// letter with every stored word, keeping the best common-prefix length and
// how many words reach it. O(N * Q * prefix length): fine while N, Q <= 1,000
// and the total length is <= 10^5, times out on the last subtask (its first
// case has 10^5 words and 10^5 queries).
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n, q;
  cin >> n >> q;
  vector<string> words(n);
  for (auto& w : words) cin >> w;
  string t;
  for (int j = 0; j < q; j++) {
    cin >> t;
    int best = 0, count = 0;
    for (const string& w : words) {
      int k = 0;
      while (k < (int)w.size() && k < (int)t.size() && w[k] == t[k]) k++;
      if (k > best) {
        best = k;
        count = 1;
      } else if (k == best) {
        count++;
      }
    }
    cout << best << ' ' << count << '\n';
  }
}
