#!/usr/bin/env python3
"""Heuristic lower bounds for ex(n,G4): simulated annealing maximising
edges - penalty*(#G4 copies).  Heuristic only; exactness comes from MILP."""
import itertools, json, math, random, sys, time
from solve1021 import pairs, find_copies

def count_copies(n, edges, cap=100000):
    adj = [0] * n
    for u, v in edges:
        adj[u] |= 1 << v; adj[v] |= 1 << u
    return sum(1 for _ in find_copies(n, adj, cap=cap))

def anneal(n, seconds=60, seed=1):
    rng = random.Random(seed)
    P = pairs(n); m = len(P)
    # start: K9 on vertices 0..8 plus pendants to vertex 0 (G4-free, 36+n-9)
    x = [0] * m
    for i, (u, v) in enumerate(P):
        if v <= 8 or u == 0:
            x[i] = 1
    def score(x):
        edges = [P[i] for i in range(m) if x[i]]
        return sum(x) - 3 * count_copies(n, edges), sum(x)
    cur, cure = score(x)
    best = (cure if cur == cure else -1, list(x))
    t0 = time.time()
    it = 0
    while time.time() - t0 < seconds:
        it += 1
        T = 2.0 * (1 - (time.time() - t0) / seconds) + 0.05
        i = rng.randrange(m)
        x[i] ^= 1
        s, e = score(x)
        if s >= cur or rng.random() < math.exp((s - cur) / T):
            cur, cure = s, e
            if s == e and e > best[0]:
                best = (e, list(x))
        else:
            x[i] ^= 1
    edges = [list(P[i]) for i in range(m) if best[1][i]]
    return {"n": n, "lower_bound": best[0], "edges": edges,
            "copies": count_copies(n, [tuple(e) for e in edges]), "iterations": it}

if __name__ == "__main__":
    out = []
    for n in [int(a) for a in sys.argv[1:]] or [11, 12, 13, 14]:
        r = anneal(n, seconds=45, seed=n)
        print(json.dumps(r), flush=True); out.append(r)
    json.dump(out, open("heuristic1021.json", "w"), indent=1)
