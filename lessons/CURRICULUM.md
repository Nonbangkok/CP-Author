# Curriculum plan

Owner's topic list and writing decisions (2026-11-20). Status: all three
batches written and verified (2026-11-20); waiting for the owner's review and
the production import (steps at the end of this file).

## Decisions

| Question | Decision |
|---|---|
| Practice problems | **New problems in this grader** for every lesson, 2–4 each, authored in CP-Author (statement, generator, reference solution, testcases) — no external judges. |
| Depth | **Standard, 12–20 minutes**: idea → worked example → complexity → common pitfalls → hints. Same shape as the *Data Structures (CP::)* lessons. |
| Code | **Full C++ templates** (tested reference implementations); problem-specific answers stay in `:::hint`. |
| Tracks | **By level**: Foundations → Intermediate → Advanced. *Data Structures (CP::)* stays as its own track beside them. |
| Voice | Thai, friendly and casual; UI and identifiers in English (see README.md). |

## Tracks

`P` = planned new problems (ids to be assigned when written). Problems are
standard (stdin/stdout) problems, C++ and Python allowed.

### 1. Foundations (`foundations`)

| Module | Lesson | Topic from the list | P |
|---|---|---|---|
| Getting started | C++ for Competitive Programming | programming | 3 |
| Getting started | Time & Space Complexity | time & space complexity, Big O | 2 |
| STL | Containers & Sorting (vector, pair, sort) | stl | 3 |
| STL | set, map, priority_queue, deque | stl | 3 |
| Recursion | Thinking Recursively | recursive | 3 |
| Binary search | Binary Search on an Array | bsearch on array | 3 |
| Binary search | Binary Search on the Answer | bsearch on answer | 3 |
| Techniques | Two Pointers | two pointer | 3 |
| Techniques | Sliding Window | sliding window | 3 |
| Math tools | Binary Exponentiation | binary expo | 2 |
| Math tools | Bitmasks | bitmasks | 3 |

### 2. Intermediate (`intermediate`)

| Module | Lesson | Topic from the list | P |
|---|---|---|---|
| Greedy | Greedy Choices and Exchange Arguments | greedy | 3 |
| Divide & conquer | Divide and Conquer | devide & conquer | 3 |
| Search | State Space Search (backtracking, BFS over states) | state space search | 3 |
| Dynamic programming | DP Basics (1D states) | dp | 3 |
| Dynamic programming | DP on Grids & Knapsack | dp | 3 |
| Graphs | Graphs, BFS and DFS | graph + graph algo | 3 |
| Graphs | Flood Fill on Grids | flood fill | 3 |
| Graphs | Shortest Paths (Dijkstra, Bellman–Ford, Floyd–Warshall) | graph algo | 3 |
| Trees | Tree Basics (DFS, depth, subtree size, diameter) | tree + tree algo | 3 |
| Trees | Lowest Common Ancestor (binary lifting) | tree algo | 2 |
| Stack & queue tricks | Monotonic Stack & Monotonic Queue | monotonic queue & stack | 3 |
| Sweeping | Sweep Line | sweep line | 3 |
| Strings | String Algorithms (hashing, KMP, Z) | string algorithms | 3 |

### 3. Advanced (`advanced`)

| Module | Lesson | Topic from the list | P |
|---|---|---|---|
| MST | Minimum Spanning Tree (Kruskal + DSU, Prim) | mst + mst algo | 3 |
| Range queries | Fenwick Tree | fenwick tree | 3 |
| Range queries | Segment Tree | segment tree | 3 |
| Range queries | Segment Tree with Lazy Propagation | segment tree | 2 |
| Math tools | Matrix Exponentiation | matrix expo | 2 |

Total: 29 lessons, about 82 new problems.

## Order of work

1. **Standard-problem harness** — done: `standard-problems/` next to
   `header-problems/` (pilot `lp_bsa01_count_range` for *Binary Search on an
   Array* builds, verifies and imports into the OJ): same Docker image, statement template and verify
   contract (reference AC on all cases, `slow` TLE where a complexity is
   promised), but stdin/stdout problems and an import ZIP for the OJ's batch
   upload. Lessons cannot ship before their problems exist in the grader.
2. **Batch 1 — Foundations** (11 lessons, ~31 problems), imported and reviewed
   by the owner. **Written (2026-11-20):** 11 lessons in `lessons/foundations/`,
   31 problems `lp_*` (all verified in one serial run; slow.cpp margins 3.1x–>30x),
   problems ZIP + lessons bundle accepted by the OJ importers on a scratch
   database. Waiting for the owner's review and the production import.
3. **Batch 2 — Intermediate** (13 lessons, ~38 problems). **Written (2026-11-20):** 13 lessons in
   `lessons/intermediate/` (Shortest Paths became its own module next to Graphs), 38 problems
   `lp_*` (gr, dc, ss, str, dp, dpk, gph, ff, sp, tr, lca, mono, swp). All 69 problems verified in
   one serial run (references <= 31% of the limit, slow.cpp >= 3.1x over it); the 69-problem ZIP
   (239 MiB uncompressed) and the 31-lesson bundle import cleanly with the OJ's importers.
   Reading times calibrated to ~1,125 bytes per minute (18–28 min).
4. **Batch 3 — Advanced** (5 lessons, ~13 problems). **Written (2026-11-20):** 5 lessons in
   `lessons/advanced/` (MST, Fenwick Tree, Segment Tree, Lazy Propagation, Matrix Exponentiation),
   13 problems `lp_*` (mst, fw, seg, lazy, mat). All 82 problems verified in one serial run
   (Batch 3 references <= 7% of the limit, Python <= 14% of its x4 limit, slow.cpp >= 3.0x over
   it); the 82-problem ZIP (302 MiB uncompressed, 1,804 entries) and the 36-lesson bundle import cleanly with the OJ's importers.
   Fenwick and segment trees are sized at N, Q <= 5*10^4 so Python passes with room to spare.

Each batch: problems built and verified → imported into the grader (hidden,
then published) → lessons bundle dry-run → owner review → import.

**End-to-end check (2026-11-20).** The 82-problem ZIP and the 36-lesson bundle
went through the OJ's own importers on a throwaway stack (Postgres 18 + backend
+ Vite, OJ branch `feat/lessons-phase2`): batch upload, Manage › Lessons dry run
(+36, no issues) and import, bulk publish, then every lesson opened in the
browser — KaTeX without errors, code tabs, problem cards and practice tables,
no horizontal overflow at 375 px — and the guest / learner / staff views of a
hidden problem, a contest problem and a hidden track. No content change was
needed.

## Production import (owner)

After OJ #58 and #59 are deployed and CP-Author #2 → #3 → #4 are merged, in a
checkout of `main`:

1. `cd standard-problems && ./run.sh build --all` → `dist/standard-problems.zip`
   (~124 MiB). Production Manage › Problems → Import ZIP. The 82 `lp_*`
   problems arrive hidden in the "Learn — …" collections.
2. Publish them: Hidden tab → select all → Show, until the tab reads 0.
3. `cd ../lessons && ./run.sh build` → `dist/lessons-bundle.zip`. Production
   Manage › Lessons → drop it; the dry run must show +36 added, 0 issues, four
   new tracks. Import. (Tracks are visible at once; Hide them on that page
   first if you want to read them as staff before learners do.)


## Batch 4 — closing the syllabus gaps (planned 2026-12-04)

### Why

All 29 lessons on the owner's original list (plus the 7 CP:: lessons) are
written, reviewed and voiced in พี่สอนน้อง. Compared with the IOI syllabus,
TOI / สอวน. camp material and the USACO Guide, the site still misses topics
Thai students meet in real contests: number theory and combinatorics, prefix
sums as a lesson of their own, DSU, topological order, most of DP beyond the
basics, and the whole advanced layer (connectivity, geometry, tree
decompositions, DP optimisations, flow, suffix structures). The owner asked for
all of it in one push: levels A + B + C below, 29 lessons, about 76 new problems.

### Goals, non-goals, anti-goals

* **Goals.** Every lesson below exists with 2–3 new verified problems,
  reads like the current lessons (same depth, same voice), and links from the
  existing lessons that touch the topic.
* **Build on, never re-teach.** Several topics already have a section in an
  existing lesson (1D prefix sums in complexity, the Fermat inverse in
  binary-exponentiation, DSU in mst, the two-state tree DP in tree-basics,
  coin change / unbounded knapsack in dp-basics and dp-grids-knapsack, the
  O(N²) LIS in dp-basics). The new lesson opens with a one- or two-line recap
  that names the earlier lesson, then goes further; it never repeats the
  earlier worked example, and its problems must differ in idea from the
  existing ones (`lp_cx02`, `lp_tr03`, `lp_gph03`, `lp_mst*`, `lp_dp*`, …).
* **Non-goals.** No OJ code changes. No new CP:: (header-problem) topics. The
  debugging / contest-strategy lessons (level D) are out of this batch. No Java
  references (the harness verifies C++ and Python only).
* **Anti-goals.** A complexity claim in a lesson or statement that no
  testcase proves. A problem copied or lightly reworded from another judge or
  contest. Textbook narration, or anything invented about พี่'s life. A
  lesson that grows past ~30 minutes because it tries to cover everything.

### Constraints that shape the problems

* The judge compares output text exactly (trailing spaces and the final
  newline aside). There is **no checker, no float tolerance and no
  interactive mode**, so every problem must have exactly one correct output:
  geometry uses integer coordinates and integer (or doubled-area) answers;
  flow, matching, constructive and "print any" tasks ask for a number or a
  canonical (e.g. lexicographically smallest) answer.
* No `-O2`, signed overflow is a Runtime Error, 8 MB stack. Reference
  solutions must stay ≤ ~35% of the time limit under those flags (the build
  warns past 50%), and recursion deeper than ~5·10^4 uses an explicit stack.
* Python: `solution.py` is **required for levels A and B** (proves the problem
  is fair at ×4 time); **optional for level C**, where a lesson may say
  plainly that the problem is meant for C++. Size limits so Python passes when
  a solution.py is shipped (as Fenwick/segment tree did with N, Q ≤ 5·10^4).
* Everything else follows the existing contracts unchanged:
  `standard-problems/README.md` (ten cases, subtasks smallest first,
  `slow.cpp` proving each TLE boundary, red-gate-v1 statements, deterministic
  `gen.py`) and `lessons/README.md` (module.json rules, directives, ≤ 20
  problems a lesson) plus the voice guide (พี่ narrator / น้อง reader, no
  ผู้เรียน/คุณ/ครับ, no em dash or "!" in prose, ≤ 1 stock phrase per lesson).
* Categories come from the OJ's closed list: Dynamic Programming, Greedy,
  Graph, Tree, Data Structures, String, Math, Geometry, Divide and Conquer,
  Binary Search, Constructive, Bitmasks, Sorting, Implementation, Other.
  Collections stay `Learn — Foundations / Intermediate / Advanced`.

### Approaches considered

1. One branch, one PR for all 30 lessons. Simplest to review once, but
   nothing reaches learners until the last lesson is done, and a problem with
   the shared approach would surface only at the end.
2. **Chosen by the owner: the same continuous run, landed as three PRs —
   A, then B, then C.** A's PR opens (and can be read on a local stack) while
   B is written; a correction found in A reaches B and C before they are
   written.
3. All ~78 problems first, lessons after. Rejected: a lesson and its problems
   are designed together (the example problem is the lesson's worked
   example), so separating them means rewriting one to fit the other.

### The lessons

`P` = new problems; prefix = problem id prefix (`lp_<prefix><nn>_<name>`).
Position = directory and order inside the module's `lessons` list.

**Level A — must have (PR 1: `feat/lessons-batch4-a`)**

| Lesson (slug) | Position | Covers | P | prefix |
|---|---|---|---|---|
| Prefix Sums & Difference Arrays (`prefix-sums`) | foundations/05-techniques, first | recap of the 1D sums from Time & Space Complexity, then 2D prefix sums, 1D/2D difference arrays, prefix + hashmap counting (subarrays with sum K) | 3 | `pfx` |
| Number Theory Basics (`number-theory`) | foundations/06-math-tools, first | Euclid gcd/lcm, divisibility, sieve of Eratosthenes, trial-division factorisation, divisor count/sum, smallest-prime-factor sieve | 3 | `nt` |
| Modular Inverse & Combinatorics (`modular-combinatorics`) | advanced/04-math, before matrix exponentiation | recap of the Fermat inverse from Binary Exponentiation, then factorial + inverse-factorial tables in O(N), nCr mod p, stars and bars, simple inclusion–exclusion | 3 | `comb` |
| DSU Techniques (`dsu-techniques`) | advanced/01-mst, after mst | builds on the DSU section of mst: DSU on its own (not only for MST), components carrying data (size, sum, min), parity / weighted DSU (online bipartiteness, relative values), offline deletions processed in reverse | 3 | `dsu` |
| Topological Sort & DP on DAGs (`topological-sort`) | intermediate/05-graphs, after flood-fill | Kahn and DFS order, cycle detection in a directed graph (white/grey/black), longest path / counting paths on a DAG, lexicographically smallest order | 3 | `topo` |
| DP Patterns (`dp-patterns`) | intermediate/04-dynamic-programming, after dp-grids-knapsack | builds on dp-basics: LIS in O(N log N) with reconstruction and counting, transitions over a range sped up with prefix sums, rolling arrays to save memory (coin change and unbounded knapsack are already taught and not repeated) | 3 | `dpp` |
| Bitmask DP (`bitmask-dp`) | intermediate/04-dynamic-programming, after dp-patterns | dp over subsets, assignment, TSP / Hamiltonian path, iterating masks by popcount | 3 | `bmdp` |
| Interval DP (`interval-dp`) | intermediate/04-dynamic-programming, after bitmask-dp | dp[l][r] by length, merging piles, palindromic splits, matrix-chain style | 3 | `idp` |
| Tree DP & Rerooting (`tree-dp`) | intermediate/07-trees, after tree-basics | builds on the two-state tree DP in tree-basics: rerooting for all-roots answers, subtree knapsack with the O(N²) merge argument, longest path through a node | 3 | `tdp` |

**Level B — should have (PR 2: `feat/lessons-batch4-b`)**

| Lesson (slug) | Position | Covers | P | prefix |
|---|---|---|---|---|
| Ternary Search & Real-Valued Binary Search (`ternary-search`) | foundations/04-binary-search, last | unimodal functions, integer ternary search, iterating a fixed number of times on reals (answer printed as an integer or fixed rounding) | 2 | `ter` |
| Digit DP (`digit-dp`) | intermediate/04-dynamic-programming, last | count numbers ≤ N with a digit property, tight flag, leading zeros | 2 | `ddp` |
| Trie (`trie`) | intermediate/10-strings, after string-algorithms | prefix counting, array-based trie, binary trie for maximum XOR | 3 | `trie` |
| Sparse Table (`sparse-table`) | advanced/05-range-queries-2 (new), first | idempotent RMQ in O(1), gcd queries, why sum needs O(log) | 2 | `spt` |
| Sqrt Decomposition & Mo's Algorithm (`sqrt-mo`) | advanced/05-range-queries-2, after sparse-table | blocks with point/range updates, Mo ordering, distinct count queries | 3 | `mo` |
| Euler Tour on Trees (`euler-tour`) | advanced/06-tree-techniques (new), first | tin/tout, subtree = contiguous range, subtree updates/queries with Fenwick, path sums via ±, ancestor check | 3 | `eul` |
| Small-to-Large Merging (`small-to-large`) | advanced/06-tree-techniques, after euler-tour | merging sets/maps child into parent, O(N log² N) argument, distinct colours in every subtree | 2 | `sml` |
| Strongly Connected Components (`scc`) | advanced/07-graph-connectivity (new), first | Kosaraju (iterative) and Tarjan, condensation DAG, DP on the condensation | 3 | `scc` |
| Bridges & Articulation Points (`bridges`) | advanced/07-graph-connectivity, after scc | low-link, bridges, cut vertices, 2-edge-connected components | 2 | `brg` |
| Geometry Basics (`geometry`) | advanced/08-geometry (new), only | integer vectors, cross product and orientation, segment intersection, shoelace (doubled) area, Andrew's monotone chain hull | 3 | `geo` |
| Game Theory (`game-theory`) | advanced/04-math, after matrix exponentiation | win/lose states, Nim and XOR, Sprague–Grundy values | 3 | `game` |
| Expected Value & Probability DP (`expected-value`) | advanced/04-math, after game-theory | linearity of expectation, DP on expectations, answers mod p as P·Q⁻¹ (exact, reuses the modular inverse lesson) | 2 | `ev` |

**Level C — advanced (PR 3: `feat/lessons-batch4-c`)**

| Lesson (slug) | Position | Covers | P | prefix |
|---|---|---|---|---|
| Merge Sort Tree (`merge-sort-tree`) | advanced/05-range-queries-2, after sqrt-mo | sorted lists in segment-tree nodes, count ≤ x in a range in O(log² N), when to prefer offline Fenwick | 2 | `mgt` |
| Persistent Segment Tree (`persistent-segment-tree`) | advanced/05-range-queries-2, last | path copying, versions, k-th smallest in a range | 2 | `pst` |
| Heavy-Light Decomposition (`hld`) | advanced/06-tree-techniques, after small-to-large | heavy child, chains, path queries with a segment tree, iterative DFS sizes | 3 | `hld` |
| Centroid Decomposition (`centroid`) | advanced/06-tree-techniques, last | finding a centroid, centroid tree, counting paths of length K | 2 | `cen` |
| Max Flow & Bipartite Matching (`max-flow`) | advanced/07-graph-connectivity, last | residual graph, Dinic, min cut = max flow, matching via flow (answers are numbers) | 3 | `flow` |
| Convex Hull Trick (`convex-hull-trick`) | advanced/09-dp-optimization (new), first | lines and lower envelopes, monotone CHT with a deque, Li Chao tree | 3 | `cht` |
| Divide & Conquer DP and Knuth (`dp-optimizations`) | advanced/09-dp-optimization, after convex-hull-trick | monotone optimum, D&C optimisation, Knuth's quadrangle condition (stated, not proven in full) | 2 | `dcdp` |
| Suffix Array (`suffix-array`) | advanced/10-strings (new), only | O(N log N) doubling with counting sort, LCP (Kasai), distinct substrings | 2 | `sa` |

New advanced modules and their order in `advanced/track.json`: `01-mst`,
`02-fenwick`, `03-segment-tree`, `04-math`, `05-range-queries-2`,
`06-tree-techniques`, `07-graph-connectivity`, `08-geometry`,
`09-dp-optimization`, `10-strings`. Each new module.json gets an English
title and a casual Thai summary, like the existing ones; the track
descriptions are extended to name the new topics.

### Links from existing lessons

One sentence each, pointing at the new lesson by its title, without moving
existing content: complexity (prefix sum section → Prefix Sums & Difference
Arrays), mst (end of its DSU section → DSU Techniques), dp-basics (O(N²) LIS → DP
Patterns), tree-basics (its tree-DP section → Tree DP & Rerooting),
graphs-bfs-dfs (its cycle section, for directed graphs → Topological Sort & DP on DAGs), lca
(Euler tour teaser → Euler Tour on Trees), binary-exponentiation (→ Modular
Inverse & Combinatorics). Minutes are recomputed for every touched file.

### How each PR is made

1. Problems first for a lesson, then the lesson around its example problem.
   Each problem: `./run.sh build <id>` then `./run.sh verify <id> --measure`
   until it passes; statements in red-gate-v1 Thai.
2. Every C++ block in a lesson compiles and runs with the judge's flags and
   prints what the text says; worked tables are traced by hand.
3. `lessons/run.sh check`, then independent review rounds (content + voice,
   as in the พี่/น้อง pass) until every new or touched lesson is CLEAN
   (no MUST, ≤ 2 SHOULD) with no edits after the last round.
4. Local stack: import that PR's problems ZIP and the bundle, open every new lesson
   (KaTeX, tabs, problem cards, 375 px width), then the owner reads it.
5. PR to `main` (no attribution lines); the owner merges. B is branched from
   A's tip and C from B's, each PR's base moved to `main` once the one before
   it merges.
6. Production import (owner): that PR's problems ZIP (new ids only; they
   arrive hidden → publish), then the lessons bundle (dry run first). The
   batch upload never updates an existing id beyond categories, difficulty and
   collection, so the old 82 problems are not re-imported.

### Problem ZIPs per PR (harness change)

The OJ refuses a batch upload over 500 MB uncompressed or 5,000 entries
(`ARCHIVE_LIMITS` in the OJ backend), and the 82 existing problems are already
302 MiB, so a full `--all` ZIP would pass the cap during PR 2.
`standard-problems/build.py` gains an option to write a ZIP of chosen ids
only (e.g. `./run.sh build --zip dist/batch4-a.zip <ids…>`), and each PR's
runbook step uses it. Each PR's ZIP must stay under both limits; `gen.py`
keeps tests no larger than the limits need (today's average is ~3.7 MiB a
problem). `--all` keeps working for local use.

### Left to the builder

Problem stories, exact limits and subtask splits; the second/third problem of
each lesson (the example problem follows the lesson's worked example);
difficulty ratings (in line with the existing 800–2200 spread); module
summaries' wording; which existing figures, if any, become `assets`.
