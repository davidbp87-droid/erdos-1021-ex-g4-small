#!/usr/bin/env python3
"""Exact ex(n, G_4), G_4 = 1-subdivision of K_4 (10 vertices, 12 edges).

CEGAR over binary edge variables x_e, maximise sum x_e with HiGHS
(scipy.optimize.milp).  Whenever the candidate graph contains a copy of
G_4 (branch vertices a,b,c,d and six distinct pair-vertices, each adjacent
to its two branch endpoints; extra edges allowed), add
sum_{12 copy edges} x_e <= 11.  A candidate with no copy attains the MILP
optimum over a relaxation containing all G_4-free graphs, hence exact
(optimality of each MILP is solver-trusted: HiGHS).
"""
import itertools, json, sys, time
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix

def pairs(n):
    return [(i, j) for i in range(n) for j in range(i + 1, n)]

def find_copies(n, adjmask, cap=200):
    """Yield copies as (branch tuple, dict pair->pairvertex, edge list)."""
    found = 0
    for branch in itertools.combinations(range(n), 4):
        bset = set(branch)
        bpairs = list(itertools.combinations(branch, 2))
        cand = []
        ok = True
        for (a, b) in bpairs:
            common = adjmask[a] & adjmask[b]
            common &= ~sum(1 << v for v in branch)
            lst = [v for v in range(n) if common >> v & 1]
            if not lst:
                ok = False; break
            cand.append(lst)
        if not ok:
            continue
        # distinct representatives via backtracking, most constrained first
        order = sorted(range(6), key=lambda i: len(cand[i]))
        assign = [None] * 6
        def rec(t, used):
            nonlocal found
            if found >= cap:
                return True
            if t == 6:
                edges = []
                for (a, b), w in zip(bpairs, assign):
                    edges.append((min(a, w), max(a, w)))
                    edges.append((min(b, w), max(b, w)))
                found += 1
                yield (branch, dict(zip([str(p) for p in bpairs], assign)), edges)
                return found >= cap
            i = order[t]
            for w in cand[i]:
                if w not in used:
                    assign[i] = w
                    yield from rec(t + 1, used | {w})
                    assign[i] = None
                    if found >= cap:
                        return True
            return False
        yield from rec(0, set())
        if found >= cap:
            return

def solve_ex(n, time_budget=1800, cap=2000, log=print):
    P = pairs(n); m = len(P); pidx = {e: i for i, e in enumerate(P)}
    rows, lo, hi = [], [], []
    def add(coefs, l, u):
        rows.append(coefs); lo.append(l); hi.append(u)
    for v in range(n - 1):  # degrees nonincreasing (relabeling)
        c = {}
        for e in P:
            if v in e: c[pidx[e]] = c.get(pidx[e], 0) + 1
            if v + 1 in e: c[pidx[e]] = c.get(pidx[e], 0) - 1
        add(c, 0, np.inf)
    if n > 10:
        # induced subgraph on any 10 vertices is G4-free: <= ex(10,G4)=37
        # (proved by this same program at n=10; see package log)
        for S in itertools.combinations(range(n), 10):
            add({pidx[e]: 1 for e in itertools.combinations(S, 2)}, -np.inf, 37)
    t0 = time.time(); it = 0; copies_total = 0
    while True:
        it += 1
        if rows:
            A = lil_matrix((len(rows), m))
            for r, coefs in enumerate(rows):
                for j, v in coefs.items():
                    A[r, j] = v
            cons = LinearConstraint(A.tocsr(), lo, hi)
        else:
            cons = None
        res = milp(c=-np.ones(m), constraints=cons,
                   bounds=Bounds(0, 1), integrality=np.ones(m),
                   options={"time_limit": max(10, time_budget - (time.time() - t0)), "mip_rel_gap": 0.0})
        if not res.success:
            return {"n": n, "status": "milp_failed", "message": str(res.message),
                    "iterations": it, "seconds": time.time() - t0}
        x = np.rint(res.x).astype(int)
        edges = [P[i] for i in range(m) if x[i]]
        bound = int(round(-res.fun))
        adjmask = [0] * n
        for u, v in edges:
            adjmask[u] |= 1 << v; adjmask[v] |= 1 << u
        copies = list(find_copies(n, adjmask, cap=cap))
        if not copies:
            return {"n": n, "status": "exact", "ex": len(edges),
                    "edges": [list(e) for e in edges],
                    "iterations": it, "copy_constraints": copies_total,
                    "milp_bound": bound, "seconds": time.time() - t0}
        seen = set()
        for branch, assign, cedges in copies:
            key = tuple(sorted(cedges))
            if key in seen:
                continue
            seen.add(key)
            add({pidx[e]: 1 for e in cedges}, -np.inf, 11)
            copies_total += 1
        if it % 5 == 0:
            log(f"n={n} it={it} bound={bound} rows={len(rows)} t={time.time()-t0:.1f}s")
        if time.time() - t0 > time_budget:
            return {"n": n, "status": "timeout", "bound": bound,
                    "iterations": it, "seconds": time.time() - t0}

if __name__ == "__main__":
    ns = [int(a) for a in sys.argv[1:]] or [10, 11, 12]
    out = []
    for n in ns:
        r = solve_ex(n)
        print(json.dumps(r), flush=True)
        out.append(r)
        with open("results1021_pilot.json", "w") as f:
            json.dump(out, f, indent=1)
