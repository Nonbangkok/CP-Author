// Naive: the same best[] over prefixes, but every candidate last piece
// s[j..i-1] is checked letter by letter from both ends, with no table.
// O(N^3) when most candidates are long near-palindromes: fine for N = 200,
// too slow for N = 3000 on a string that is almost all one letter.
#include <bits/stdc++.h>
using namespace std;

int main() {
  int n;
  string s;
  cin >> n >> s;
  vector<int> best(n + 1, INT_MAX);
  best[0] = 0;
  for (int i = 1; i <= n; i++)
    for (int j = 0; j < i; j++) {
      bool ok = true;
      for (int a = j, b = i - 1; a < b; a++, b--)
        if (s[a] != s[b]) {
          ok = false;
          break;
        }
      if (ok) best[i] = min(best[i], best[j] + 1);
    }
  cout << best[n] << '\n';
}
