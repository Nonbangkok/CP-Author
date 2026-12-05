#!/usr/bin/env python3
"""Testcase generator for lp_flow01_water_network.

    python3 gen.py <output-directory>

Writes input01.txt .. input10.txt, deterministic (fixed seeds), smallest first:
cases 1-3 N <= 50; cases 4-6 N <= 200; cases 7-10 N <= 500, M <= 5,000.

Every case has parallel pipes (the same u -> v twice or more), and cases 1-5,
7 and 9 have pipes that run INTO a pump's junction or OUT of a house's
junction, so water may pass through them like any other junction. In case 2
every house's junction limit is its demand // 4 (at least 1), so the water
ending at a house is squeezed by that junction's own w (a house wired to the
"in" half of a split junction gets too much there). Cases 3, 5, 7 and 9 use
capacities near 10^9 so the answer passes 2^31 and needs 64-bit. Case 1 has a
house no pump can reach. Case 8 is a chain through all 500 junctions with a
few short detours, so Dinic's level graph gets over 600 levels deep. Case 10
plants many unit-capacity cross pipes between two fat parallel routes, the
shape on which Ford-Fulkerson with an unlucky DFS order augments by one unit
at a time.
"""

import random
import sys
from pathlib import Path

MAX_N = 500
MAX_M = 5000
MAX_C = 10**9

Case = tuple[int, list[int], list[tuple[int, int]], list[tuple[int, int]], list[tuple[int, int, int]]]


def layered(rng: random.Random, n: int, m: int, layers: int, k: int, h: int,
            cap, wcap, extra_back: float) -> Case:
    """Junctions in `layers` layers (shuffled labels); pumps in the first layers,
    houses in the last. Pipes mostly go one layer forward; some skip, some run
    backward (into pump junctions too), some are repeated."""
    perm = list(range(1, n + 1))
    rng.shuffle(perm)
    layer_of = [0] * (n + 1)
    groups: list[list[int]] = [[] for _ in range(layers)]
    for i, v in enumerate(perm):
        L = i * layers // n
        layer_of[v] = L
        groups[L].append(v)
    front = [v for L in range(layers // 3 + 1) for v in groups[L]]
    back = [v for L in range(layers - 1 - layers // 3, layers) for v in groups[L]]
    pumps = rng.sample(groups[0] + [v for v in front if v not in groups[0]], k)
    houses = rng.sample([v for v in back if v not in pumps], h)
    pipes: list[tuple[int, int, int]] = []
    while len(pipes) < m:
        r = rng.random()
        if pipes and r < 0.08:
            u, v, _ = rng.choice(pipes)               # a parallel pipe
            pipes.append((u, v, cap()))
            continue
        L = rng.randrange(layers - 1)
        if r < 0.08 + extra_back:                     # backward pipe, often into a pump
            u = rng.choice(groups[L + 1])
            v = rng.choice(pumps) if rng.random() < 0.3 else rng.choice(groups[L])
        else:
            step = 1 if rng.random() < 0.85 else min(2, layers - 1 - L)
            u = rng.choice(groups[L])
            v = rng.choice(groups[min(layers - 1, L + step)])
        if u != v:
            pipes.append((u, v, cap()))
    w = [wcap() for _ in range(n)]
    return (n, w, [(x, cap()) for x in pumps], [(y, cap()) for y in houses], pipes)


def chain(rng: random.Random, n: int, m: int) -> Case:
    """1 -> 2 -> ... -> n (relabelled), plus short detours that skip 2..3 junctions."""
    perm = list(range(1, n + 1))
    rng.shuffle(perm)
    pipes = [(perm[i], perm[i + 1], rng.randint(MAX_C // 2, MAX_C)) for i in range(n - 1)]
    while len(pipes) < m:
        i = rng.randrange(n - 3)
        j = i + rng.randint(2, 3)
        pipes.append((perm[i], perm[j], rng.randint(1, MAX_C // 4)))
    w = [rng.randint(MAX_C // 2, MAX_C) for _ in range(n)]
    pumps = [(perm[0], MAX_C), (perm[1], rng.randint(1, MAX_C))]
    houses = [(perm[-1], MAX_C)]
    rng.shuffle(pipes)
    return (n, w, pumps, houses, pipes)


def ff_trap(rng: random.Random, n: int, m: int) -> Case:
    """Two fat routes A and B of length ~n/2 from the pump to the house, joined by
    many capacity-1 cross pipes in both directions."""
    half = (n - 2) // 2
    pump, house = 1, n
    A = list(range(2, 2 + half))
    B = list(range(2 + half, 2 + 2 * half))
    pipes = [(pump, A[0], MAX_C), (pump, B[0], MAX_C), (A[-1], house, MAX_C), (B[-1], house, MAX_C)]
    fat = lambda: rng.randint(3 * 10**8, 5 * 10**8)
    pipes += [(A[i], A[i + 1], fat()) for i in range(half - 1)]
    pipes += [(B[i], B[i + 1], fat()) for i in range(half - 1)]
    pipes += [(pump, v, MAX_C) for v in range(2 + 2 * half, n)]   # odd n: one spare junction
    while len(pipes) < m:
        i = rng.randrange(half)
        j = rng.randrange(half)
        pipes.append((A[i], B[j], 1) if rng.random() < 0.5 else (B[i], A[j], 1))
    perm = list(range(1, n + 1))
    rng.shuffle(perm)
    mp = lambda v: perm[v - 1]
    pipes = [(mp(u), mp(v), c) for u, v, c in pipes]
    rng.shuffle(pipes)
    return (n, [MAX_C] * n, [(mp(pump), MAX_C)], [(mp(house), MAX_C)], pipes)


def validate(case: Case, cap_n: int) -> None:
    n, w, pumps, houses, pipes = case
    assert 2 <= n <= cap_n <= MAX_N and len(w) == n
    assert 1 <= len(pipes) <= MAX_M
    assert pumps and houses and len(pumps) + len(houses) <= n
    spots = [x for x, _ in pumps] + [y for y, _ in houses]
    assert len(set(spots)) == len(spots)
    for x in spots:
        assert 1 <= x <= n
    for c in w + [a for _, a in pumps] + [d for _, d in houses] + [c for _, _, c in pipes]:
        assert 1 <= c <= MAX_C
    for u, v, _ in pipes:
        assert 1 <= u <= n and 1 <= v <= n and u != v


def main() -> None:
    out = Path(sys.argv[1])
    cases: list[tuple[Case, int]] = []

    # --- subtask 1: N <= 50
    rng = random.Random(20261205 + 501)
    small = lambda: rng.randint(1, 12)
    c1 = layered(rng, 10, 24, 4, 2, 2, small, lambda: rng.randint(4, 20), 0.1)
    n, w, pumps, houses, pipes = c1
    lonely = [v for v in range(1, n + 1) if v not in {x for x, _ in pumps} | {y for y, _ in houses}][0]
    pipes = [(u, v, c) for u, v, c in pipes if v != lonely]   # nothing flows into `lonely`
    houses = houses + [(lonely, 7)]
    cases.append(((n, w, pumps, houses, pipes), 50))
    rng = random.Random(20261205 + 502)
    n, w, pumps, houses, pipes = layered(rng, 50, 400, 6, 5, 6, lambda: rng.randint(1, 100),
                                         lambda: rng.randint(40, 300), 0.1)
    for y, d in houses:                        # a tight junction right at each house:
        w[y - 1] = max(1, d // 4)               # its own water must squeeze through w
    cases.append(((n, w, pumps, houses, pipes), 50))
    rng = random.Random(20261205 + 503)
    cases.append((layered(rng, 50, 600, 5, 6, 6, lambda: rng.randint(MAX_C // 3, MAX_C),
                          lambda: rng.randint(MAX_C // 2, MAX_C), 0.1), 50))

    # --- subtask 2: N <= 200
    rng = random.Random(20261205 + 504)
    cases.append((layered(rng, 200, 2500, 10, 12, 15, lambda: rng.randint(1, 1000),
                          lambda: rng.randint(500, 4000), 0.12), 200))
    rng = random.Random(20261205 + 505)
    cases.append((layered(rng, 200, 5000, 6, 30, 30, lambda: rng.randint(1, MAX_C),
                          lambda: rng.randint(1, MAX_C), 0.1), 200))
    rng = random.Random(20261205 + 506)
    cases.append((ff_trap(rng, 200, 3000), 200))

    # --- subtask 3: N <= 500, M <= 5,000
    rng = random.Random(20261205 + 507)
    cases.append((layered(rng, 500, 5000, 12, 40, 40, lambda: rng.randint(MAX_C // 10, MAX_C),
                          lambda: rng.randint(MAX_C // 5, MAX_C), 0.1), MAX_N))
    rng = random.Random(20261205 + 508)
    cases.append((chain(rng, 500, 1500), MAX_N))
    rng = random.Random(20261205 + 509)
    cases.append((layered(rng, 500, 5000, 20, 25, 25, lambda: rng.randint(1, MAX_C),
                          lambda: rng.randint(MAX_C // 4, 2 * MAX_C // 3), 0.15), MAX_N))
    rng = random.Random(20261205 + 510)
    cases.append((ff_trap(rng, 500, 5000), MAX_N))

    assert len(cases) == 10
    for index, (case, cap_n) in enumerate(cases, start=1):
        validate(case, cap_n)
        n, w, pumps, houses, pipes = case
        lines = [f"{n} {len(pipes)} {len(pumps)} {len(houses)}", " ".join(map(str, w))]
        lines += [f"{x} {a}" for x, a in pumps]
        lines += [f"{y} {d}" for y, d in houses]
        lines += [f"{u} {v} {c}" for u, v, c in pipes]
        (out / f"input{index:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
