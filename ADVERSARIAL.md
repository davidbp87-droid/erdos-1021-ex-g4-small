# Adversarial self-audit (#1021)

No independent reviewer was available (depth-limited subagent); this is a
self-audit plus independent code paths.

1. **Copy definition gap?** A G4 copy = 4 branch vertices + 6 distinct
   pair vertices, each pair vertex adjacent to its two branch endpoints;
   extra edges allowed (subgraph, not induced). The finder enumerates all
   branch 4-sets and all systems of distinct representatives. The verifier
   re-checks witnesses by ordered branch permutations, independently.
2. **CEGAR exactness?** Copy constraints only exclude graphs containing
   G4; degree-ordering only excludes relabellings. A G4-free candidate
   attaining the MILP optimum over this relaxation is therefore extremal,
   modulo HiGHS proving each MILP optimum (solver-trusted, declared;
   mip_rel_gap = 0).
3. **10-set constraints circular?** They use ex(10, G4) = 37 proved by the
   same program at n = 10 in the same package; declared in code/README.
   They are valid for any G4-free graph regardless of solver trust in the
   n = 11 run, given the n = 10 value.
4. **Negative controls:** G4 itself and K10 detected as containing G4;
   extremal witness verified G4-free; heuristic constructions verified
   G4-free before being claimed as lower bounds.
5. **Novelty overstated?** Asymptotic theorem credited to Conlon–Lee /
   Janzer; claim is only the small exact value(s), no priority proof.
