// Reference for lp_cht02_taxi_fares: a Li Chao tree over the distances
// 1..D (D = 10^6) with segment insertion and a rollback log.
//   Add (1 a b lo hi): the fare a + b d is a line over d. [lo, hi] splits into
//     O(log D) tree nodes that lie inside it; in each one the line runs the
//     usual Li Chao descent (keep the line that wins at mid, carry the loser
//     to the half where it can still win). Every node whose line changes is
//     pushed on the log as (node, old line) before it changes, O(log^2 D) per
//     add at most.
//   Cancel (3): the active companies always form a stack (only the newest one
//     can be cancelled), so cancelling pops the log back to the size it had
//     before that company was added, restoring each node's old line.
//   Ask (2 d): the minimum over the lines on the root-to-leaf path of d.
// An empty node holds a line with a = INF, which never wins and is never
// carried down. Fares stay within 2 * 10^12 (|a| <= 10^12, |b d| <= 10^12),
// so long long is enough; the descent is a loop and the split recursion is
// only log D deep.
#include <bits/stdc++.h>
using namespace std;

typedef long long ll;
const ll INF = LLONG_MAX / 4;
const int D = 1000000;

struct Line {
  ll a, b;                                     // fare a + b d; a = INF means "no line"
  ll at(ll d) const { return a == INF ? INF : a + b * d; }
};

vector<Line> tr;
vector<pair<int, Line>> logs;                  // (node, line it had before)

void put(int v, const Line& ln) {
  logs.push_back({v, tr[v]});
  tr[v] = ln;
}

// Li Chao descent of ln inside node v, which covers [l, r] (all inside the company's range)
void descend(int v, int l, int r, Line ln) {
  while (true) {
    Line cur = tr[v];
    bool winL = ln.at(l) < cur.at(l), winR = ln.at(r) < cur.at(r);
    if (!winL && !winR) return;                // ln never better here
    if (winL && winR) { put(v, ln); return; }  // ln better on the whole node
    int m = (l + r) / 2;
    if (ln.at(m) < cur.at(m)) { put(v, ln); swap(ln, cur); }
    // now tr[v] wins at m; the loser ln can only win on one side of m
    if (ln.at(l) < tr[v].at(l)) { v = 2 * v; r = m; }
    else { v = 2 * v + 1; l = m + 1; }
  }
}

void insert(int v, int l, int r, int lo, int hi, const Line& ln) {
  if (hi < l || r < lo) return;
  if (lo <= l && r <= hi) { descend(v, l, r, ln); return; }
  int m = (l + r) / 2;
  insert(2 * v, l, m, lo, hi, ln);
  insert(2 * v + 1, m + 1, r, lo, hi, ln);
}

ll query(int d) {
  int v = 1, l = 1, r = D;
  ll best = INF;
  while (true) {
    best = min(best, tr[v].at(d));
    if (l == r) return best;
    int m = (l + r) / 2;
    if (d <= m) { v = 2 * v; r = m; }
    else { v = 2 * v + 1; l = m + 1; }
  }
}

int main() {
  int q;
  if (scanf("%d", &q) != 1) return 0;
  tr.assign(4 * D, Line{INF, 0});
  vector<size_t> mark;                         // log size before each active company
  string out;
  char buf[24];
  for (int i = 0; i < q; i++) {
    int t;
    scanf("%d", &t);
    if (t == 1) {
      ll a, b;
      int lo, hi;
      scanf("%lld %lld %d %d", &a, &b, &lo, &hi);
      mark.push_back(logs.size());
      insert(1, 1, D, lo, hi, Line{a, b});
    } else if (t == 2) {
      int d;
      scanf("%d", &d);
      ll r = query(d);
      snprintf(buf, sizeof buf, "%lld\n", r == INF ? -1LL : r);
      out += buf;
    } else {
      size_t keep = mark.back();
      mark.pop_back();
      while (logs.size() > keep) {
        tr[logs.back().first] = logs.back().second;
        logs.pop_back();
      }
    }
  }
  fputs(out.c_str(), stdout);
}
