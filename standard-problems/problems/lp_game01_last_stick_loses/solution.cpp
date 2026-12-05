// Reference for lp_game01_last_stick_loses: win/lose DP over the pile size,
// built once up to the largest query, O(maxN * K). Misere rule: a player who
// cannot take any allowed amount wins (the other player took the last sticks),
// so every position with no move is a WIN for the player to move.
#include <bits/stdc++.h>
using namespace std;

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int k, q;
  cin >> k >> q;
  vector<int> s(k);
  for (int &x : s) cin >> x;
  sort(s.begin(), s.end());
  vector<int> n(q);
  int maxN = 0;
  for (int &x : n) {
    cin >> x;
    maxN = max(maxN, x);
  }
  vector<char> win(maxN + 1, 0);
  for (int m = 0; m <= maxN; m++) {
    bool canMove = false, w = false;
    for (int x : s) {
      if (x > m) break;
      canMove = true;
      if (!win[m - x]) {
        w = true;
        break;
      }
    }
    win[m] = canMove ? w : true;  // stuck: the opponent made the last pick
  }
  string out;
  out.reserve(q * 7);
  for (int x : n) out += win[x] ? "First\n" : "Second\n";
  cout << out;
}
