// Reference for lp_cen01_marked_pairs: centroid decomposition, run twice.
//   answer = (pairs at distance exactly K in the whole tree)
//          - (pairs at distance exactly K whose whole path avoids every
//             marked post, i.e. pairs inside one piece of the forest left
//             after deleting the marked posts).
// count() decomposes every piece of the posts that are not yet removed. For
// a piece it finds the centroid c with a BFS order (sizes from the reversed
// order), then counts the pairs through c: the children of c are walked one
// by one, each child's depth histogram is matched against the histogram of
// everything seen so far (c itself is depth 0), then merged in. Histograms
// are sized by the piece's depth, never by K, so a level costs O(piece) and
// a whole run O(N log N). c is then removed and its neighbours start the
// next pieces. No recursion anywhere, so a 2*10^5 path is fine. Plain arrays
// because the judge compiles without -O2.
#include <bits/stdc++.h>
using namespace std;

const int MAXN = 200005;
int n, k;
int adjStart[MAXN + 1], adjList[2 * MAXN], par_[MAXN], order_[MAXN], sz_[MAXN],
    dep_[MAXN], stk[MAXN];
char removed_[MAXN], vis[MAXN];
long long seen[MAXN], sub[MAXN];  // seen[d]: posts at depth d so far; sub[d]: this child

int findCentroid(int start) {
  int total = 0;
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
  return start;  // unreachable: a centroid always exists
}

long long throughCentroid(int c) {
  long long res = 0;
  int seenMax = 0;
  seen[0] = 1;  // c itself
  for (int e0 = adjStart[c]; e0 < adjStart[c + 1]; e0++) {
    int w = adjList[e0];
    if (removed_[w]) continue;
    int cnt = 0, subMax = 0;
    order_[cnt++] = w;
    par_[w] = c;
    dep_[w] = 1;
    for (int i = 0; i < cnt; i++) {
      int u = order_[i], d = dep_[u];
      sub[d]++;
      if (d > subMax) subMax = d;
      if (d == k) continue;  // deeper posts are too far for any pair
      for (int e = adjStart[u]; e < adjStart[u + 1]; e++) {
        int v = adjList[e];
        if (v != par_[u] && !removed_[v]) {
          par_[v] = u;
          dep_[v] = d + 1;
          order_[cnt++] = v;
        }
      }
    }
    for (int d = 1; d <= subMax; d++) {
      int need = k - d;
      if (need <= seenMax) res += sub[d] * seen[need];
    }
    for (int d = 1; d <= subMax; d++) {
      seen[d] += sub[d];
      sub[d] = 0;
    }
    if (subMax > seenMax) seenMax = subMax;
  }
  for (int d = 0; d <= seenMax; d++) seen[d] = 0;
  return res;
}

long long countPairs(int top) {  // stk[0..top) holds one start per piece
  long long res = 0;
  while (top > 0) {
    int c = findCentroid(stk[--top]);
    res += throughCentroid(c);
    removed_[c] = 1;
    for (int e = adjStart[c]; e < adjStart[c + 1]; e++)
      if (!removed_[adjList[e]]) stk[top++] = adjList[e];
  }
  return res;
}

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  cin >> n >> k;
  string mark;
  cin >> mark;
  static int eu[MAXN], ev[MAXN], deg[MAXN + 1];
  for (int v = 2; v <= n; v++) {
    int p;
    cin >> p;
    eu[v] = v;
    ev[v] = p;
    deg[v]++;
    deg[p]++;
  }
  adjStart[1] = 0;
  for (int v = 1; v <= n; v++) adjStart[v + 1] = adjStart[v] + deg[v];
  static int fillAt[MAXN + 1];
  for (int v = 1; v <= n; v++) fillAt[v] = adjStart[v];
  for (int v = 2; v <= n; v++) {
    adjList[fillAt[eu[v]]++] = ev[v];
    adjList[fillAt[ev[v]]++] = eu[v];
  }

  stk[0] = 1;
  long long all = countPairs(1);

  // The forest: marked posts are removed up front; one start per piece.
  for (int v = 1; v <= n; v++) removed_[v] = (mark[v - 1] == '1');
  int top = 0;
  for (int v = 1; v <= n; v++) {
    if (removed_[v] || vis[v]) continue;
    stk[top++] = v;
    int cnt = 0;
    order_[cnt++] = v;
    vis[v] = 1;
    for (int i = 0; i < cnt; i++)
      for (int e = adjStart[order_[i]]; e < adjStart[order_[i] + 1]; e++) {
        int w = adjList[e];
        if (!removed_[w] && !vis[w]) {
          vis[w] = 1;
          order_[cnt++] = w;
        }
      }
  }
  long long clean = countPairs(top);
  cout << all - clean << '\n';
}
