// Naive: recursive set-partition enumeration. Student k joins one of the
// groups opened so far (if it has room) or opens a new one, so every split is
// listed exactly once (Bell(N) splits when G = N), and each finished split is
// scored by checking all N(N-1)/2 pairs. Fine for N <= 9 (Bell(9) = 21,147
// splits), times out on the last subtask (Bell(13) = 27,644,437 splits, about
// 2 * 10^9 pair checks). Recursion depth is N.
#include <bits/stdc++.h>
using namespace std;

int n, cap;
vector<vector<long long>> s;
vector<int> group, groupSize;
long long best = LLONG_MIN;

void place(int k, int opened) {
  if (k == n) {
    long long total = 0;
    for (int i = 0; i < n; i++)
      for (int j = i + 1; j < n; j++)
        if (group[i] == group[j]) total += s[i][j];
    best = max(best, total);
    return;
  }
  for (int g = 0; g <= opened && g < n; g++) {  // g == opened: a new group
    if (groupSize[g] >= cap) continue;
    group[k] = g;
    groupSize[g]++;
    place(k + 1, max(opened, g + 1));
    groupSize[g]--;
  }
}

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  cin >> n >> cap;
  s.assign(n, vector<long long>(n));
  for (auto &row : s)
    for (auto &x : row) cin >> x;
  group.assign(n, 0);
  groupSize.assign(n, 0);
  place(0, 0);
  cout << best << '\n';
}
