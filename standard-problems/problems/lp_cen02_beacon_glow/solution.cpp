// Reference for lp_cen02_beacon_glow: centroid tree with two Fenwick trees
// (count, sum of keys) per centroid and per (centroid, parent) pair.
// Built once with explicit stacks: every node x stores, for each centroid c
// whose piece contains x (top-down, level 0 first), c and dist(x, c).
// A beacon u with power p reaches v exactly when p - dist(u, v) >= 1, and
// then it adds p - dist(u, v) to v's brightness.
//   A[c]: lit beacons u in c's piece, key p - dist(u, c).
//   B[c]: the same beacons, key p - dist(u, parent centroid of c).
// For v and its centroid ancestor c at distance d, A[c] gives the beacons
// with key >= d + 1, adding key - d each. The ones in v's own child piece
// ch (the next ancestor of v) were paired through c with a walk that is not
// their real path; B[ch] holds exactly them with the same keys, so they are
// subtracted, and they are counted for real at a deeper centroid. Every
// (u, v) pair is counted once, at the top centroid of their path, where
// dist(u, c) + dist(c, v) = dist(u, v). Keys are clamped to the piece size
// for the index (no threshold is larger), but the sums keep the real key.
// O(log^2 N) per operation. No recursion, so a 10^5 path is fine. Plain
// arrays because the judge compiles without -O2.
#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005, LOG = 18;
int n, q;
int adjStart[MAXN + 1], adjList[2 * MAXN], par_[MAXN], order_[MAXN], sz_[MAXN],
    dist_[MAXN];
char removed_[MAXN];
int lev[MAXN], compSize[MAXN];
int ancC[MAXN][LOG], ancD[MAXN][LOG];
long long offA[MAXN], offB[MAXN];
struct Cell {
  long long sum;
  int cnt;
};
const int CELLS = 4000000;  // sum of (2 * piece + 3) over all centroids < 3.8 * 10^6
Cell fw[CELLS];
int litPower[MAXN];  // 0 = off

int findCentroid(int start, int& total) {
  total = 0;
  order_[total++] = start;
  par_[start] = 0;
  for (int i = 0; i < total; i++) {
    int u = order_[i];
    for (int e = adjStart[u]; e < adjStart[u + 1]; e++) {
      int v = adjList[e];
      if (v != par_[u] && !removed_[v]) {
        par_[v] = u;
        order_[total++] = v;
      }
    }
  }
  for (int i = 0; i < total; i++) sz_[order_[i]] = 1;
  for (int i = total - 1; i >= 1; i--) sz_[par_[order_[i]]] += sz_[order_[i]];
  for (int i = 0; i < total; i++) {
    int u = order_[i], biggest = total - sz_[u];
    for (int e = adjStart[u]; e < adjStart[u + 1]; e++) {
      int v = adjList[e];
      if (v != par_[u] && !removed_[v] && sz_[v] > biggest) biggest = sz_[v];
    }
    if (2 * biggest <= total) return u;
  }
  return start;
}

// Fenwick over positions 1..cap stored at base + 1 .. base + cap. A key k is
// kept at position cap + 1 - min(k, cap), so "key >= t" is a prefix.
void fwAdd(long long base, int cap, int key, int dc, long long ds) {
  Cell* t = fw + base;
  for (int i = cap + 1 - min(key, cap); i <= cap; i += i & -i) {
    t[i].cnt += dc;
    t[i].sum += ds;
  }
}
void fwAtLeast(long long base, int cap, int t, long long& c, long long& s) {
  c = 0;
  s = 0;
  const Cell* f = fw + base;
  for (int i = cap + 1 - t; i > 0; i -= i & -i) {
    c += f[i].cnt;
    s += f[i].sum;
  }
}

void change(int u, int p, int sign) {
  for (int l = 0; l <= lev[u]; l++) {
    int c = ancC[u][l];
    int key = p - ancD[u][l];
    if (key >= 1) fwAdd(offA[c], compSize[c], key, sign, (long long)sign * key);
    if (l > 0) {
      int keyB = p - ancD[u][l - 1];
      if (keyB >= 1) fwAdd(offB[c], compSize[c] + 1, keyB, sign, (long long)sign * keyB);
    }
  }
}

void ask(int v, long long& cnt, long long& bright) {
  cnt = 0;
  bright = 0;
  for (int l = 0; l <= lev[v]; l++) {
    int c = ancC[v][l], d = ancD[v][l];
    long long a, s;
    fwAtLeast(offA[c], compSize[c], d + 1, a, s);
    cnt += a;
    bright += s - (long long)d * a;
    if (l < lev[v]) {
      int ch = ancC[v][l + 1];
      fwAtLeast(offB[ch], compSize[ch] + 1, d + 1, a, s);
      cnt -= a;
      bright -= s - (long long)d * a;
    }
  }
}

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  cin >> n >> q;
  static int pv[MAXN], deg[MAXN + 1], fillAt[MAXN + 1];
  for (int v = 2; v <= n; v++) {
    cin >> pv[v];
    deg[v]++;
    deg[pv[v]]++;
  }
  adjStart[1] = 0;
  for (int v = 1; v <= n; v++) adjStart[v + 1] = adjStart[v] + deg[v];
  for (int v = 1; v <= n; v++) fillAt[v] = adjStart[v];
  for (int v = 2; v <= n; v++) {
    adjList[fillAt[v]++] = pv[v];
    adjList[fillAt[pv[v]]++] = v;
  }

  // Build the centroid tree: stack of (start of a piece, its parent centroid).
  vector<pair<int, int>> st = {{1, 0}};
  long long used = 0;
  while (!st.empty()) {
    auto [s, pc] = st.back();
    st.pop_back();
    int total;
    int c = findCentroid(s, total);
    lev[c] = pc ? lev[pc] + 1 : 0;
    compSize[c] = total;
    offA[c] = used;
    used += total + 1;
    offB[c] = used;
    used += total + 2;
    // distances from c to its whole piece
    int cnt = 0;
    order_[cnt++] = c;
    par_[c] = 0;
    dist_[c] = 0;
    for (int i = 0; i < cnt; i++) {
      int u = order_[i];
      ancC[u][lev[c]] = c;
      ancD[u][lev[c]] = dist_[u];
      for (int e = adjStart[u]; e < adjStart[u + 1]; e++) {
        int v = adjList[e];
        if (v != par_[u] && !removed_[v]) {
          par_[v] = u;
          dist_[v] = dist_[u] + 1;
          order_[cnt++] = v;
        }
      }
    }
    removed_[c] = 1;
    for (int e = adjStart[c]; e < adjStart[c + 1]; e++)
      if (!removed_[adjList[e]]) st.push_back({adjList[e], c});
  }

  string out;
  while (q--) {
    int type, u;
    cin >> type >> u;
    if (type == 1) {
      int p;
      cin >> p;
      if (litPower[u]) change(u, litPower[u], -1);
      litPower[u] = p;
      change(u, p, +1);
    } else if (type == 2) {
      if (litPower[u]) change(u, litPower[u], -1);
      litPower[u] = 0;
    } else {
      long long c, b;
      ask(u, c, b);
      out += to_string(c);
      out += ' ';
      out += to_string(b);
      out += '\n';
    }
  }
  cout << out;
}
