// Naive for lp_trie01_phone_book: keep the stored names in a vector and
// compare every query with every stored name. O(stored names * |p|) per
// query: fine while Q <= 5,000 and the total length is <= 10^5, times out on
// the last subtask (its first case has 10^5 names and 10^5 queries).
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int q;
  cin >> q;
  vector<string> book;
  string op, s;
  for (int i = 0; i < q; i++) {
    cin >> op >> s;
    if (op == "+") {
      book.push_back(s);
    } else if (op == "-") {
      for (size_t j = 0; j < book.size(); j++) {
        if (book[j] == s) {
          book[j] = book.back();
          book.pop_back();
          break;
        }
      }
    } else {
      int starts = 0, prefixes = 0;
      for (const string& name : book) {
        if (name.size() >= s.size() && name.compare(0, s.size(), s) == 0) starts++;
        if (name.size() <= s.size() && s.compare(0, name.size(), name) == 0) prefixes++;
      }
      cout << starts << ' ' << prefixes << '\n';
    }
  }
}
