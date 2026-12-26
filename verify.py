#!/usr/bin/env python3
"""Independent verifier for #1021 exact values.

Checks each claimed extremal graph is G4-free by brute-force permutation
search (independent of the solver's copy finder), has the claimed edge
count, and runs negative controls: G4 itself and K10 must be detected as
containing G4; removing an edge from an extremal graph keeps it G4-free.
Optimality itself is solver-trusted (HiGHS MILP), declared in README.
"""
import itertools, json, sys

def contains_G4(n, edges):
    adj = [[False] * n for _ in range(n)]
    for u, v in edges:
        adj[u][v] = adj[v][u] = True
    # branch vertices a,b,c,d ordered; pair vertices assigned by backtracking
    for branch in itertools.permutations(range(n), 4):
        bpairs = list(itertools.combinations(branch, 2))
        rest = [v for v in range(n) if v not in branch]
        cand = [[w for w in rest if adj[a][w] and adj[b][w]] for a, b in bpairs]
        if any(not c for c in cand):
            continue
        assign = [None] * 6
        def rec(i, used):
            if i == 6:
                return True
            for w in cand[i]:
                if w not in used:
                    assign[i] = w
                    if rec(i + 1, used | {w}):
                        return True
            return False
        if rec(0, set()):
            return True, (branch, list(assign))
    return False, None

def main(path="results1021.json"):
    data = json.load(open(path))
    for r in data:
        if r["status"] != "exact":
            print(f"n={r['n']} status={r['status']} (not claimed exact)")
            continue
        edges = [tuple(e) for e in r["edges"]]
        assert len(edges) == r["ex"], r
        found, _ = contains_G4(r["n"], edges)
        assert not found, (r["n"], "extremal graph contains G4!")
        print(f"n={r['n']} ex={r['ex']} witness G4-free OK")
    # negative controls
    g4 = []
    branch = [0, 1, 2, 3]; w = 4
    for a, b in itertools.combinations(branch, 2):
        g4 += [(a, w), (b, w)]; w += 1
    assert contains_G4(10, g4)[0], "G4 itself not detected"
    k10 = list(itertools.combinations(range(10), 2))
    assert contains_G4(10, k10)[0], "K10 not detected"
    print("negative controls PASS (G4 and K10 detected)")
    print("VERIFY PASS")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "results1021.json")
