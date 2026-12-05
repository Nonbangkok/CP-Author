// Slow version for lp_sa01_banner_pieces: O(N^2) time, O(N) memory, no
// suffix array. Rows of the all-pairs LCP table are built from the last
// start backwards: L[i][j] = (s[i] == s[j]) ? L[i+1][j+1] + 1 : 0.
// For start i, prev = max over j < i of L[i][j] and next = max over j > i.
// The substrings starting at i that appear here for the first time are the
// lengths prev+1 .. n-i; those that also appear at a later start are the
// ones up to next. Count both inside [A, B].
#include <bits/stdc++.h>
using namespace std;

typedef long long ll;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int n;
  ll A, B;
  string s;
  cin >> n >> A >> B >> s;
  vector<int> row(n + 1, 0), nxt(n + 1, 0);   // nxt = row i+1
  vector<int> prevMax(n, 0), nextMax(n, 0);
  for (int i = n - 1; i >= 0; i--) {
    for (int j = 0; j < n; j++) {
      row[j] = (s[i] == s[j]) ? nxt[j + 1] + 1 : 0;
      if (j < i) prevMax[i] = max(prevMax[i], row[j]);
      if (j > i) nextMax[i] = max(nextMax[i], row[j]);
    }
    row[n] = 0;
    swap(row, nxt);
  }
  ll X = 0, Y = 0;
  for (int i = 0; i < n; i++) {
    ll lo = max<ll>(prevMax[i] + 1, A);
    X += max<ll>(0, min<ll>(n - i, B) - lo + 1);
    Y += max<ll>(0, min<ll>(nextMax[i], B) - lo + 1);
  }
  cout << X << '\n' << Y << '\n';
}
