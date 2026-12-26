# Erdős #1021 — small exact values of ex(n, G4)

G_k is the 1-subdivision of K_k: branch vertices y_1..y_k plus one pair
vertex for each pair {i, j}, joined to y_i and y_j. The asymptotic question
(ex(n, G_k) ≪ n^{3/2−c_k}) was already answered affirmatively by
Conlon–Lee, improved by Janzer (c_k = 1/(4k−6)). This package is a finite
partial result: exact small values of ex(n, G4), where G4 has 10 vertices
and 12 edges. It is not a new solution and claims no prize.

## Result

- ex(10, G4) = 37, extremal example K9 plus a pendant vertex.
- ex(11, G4) ≥ 39 (K9 plus two vertices joined to each other and to one
  clique vertex); exact value not closed in this package (MILP run stopped after ~18 min without a bound certificate; only the lower bound is claimed).

## Method

CEGAR over a MILP (HiGHS via scipy.optimize.milp): binary edge variables,
maximise edges, nonincreasing degree sequence as symmetry breaking. Each
candidate graph is searched for G4 copies (4 branch vertices + 6 distinct
pair vertices, extra edges allowed); found copies add constraints
sum of the 12 copy edges ≤ 11. When a candidate is G4-free it attains the
MILP optimum over a relaxation containing all G4-free graphs, hence is
exact — modulo HiGHS optimality, which is solver-trusted and declared.
For n > 10, every 10-vertex induced subgraph is G4-free, so its edge sum
is ≤ ex(10, G4) = 37; these constraints are added.

## Verification

- `verify.py`: independent brute-force G4-containment check of each
  extremal witness; negative controls (G4 itself, K10 detected).
- Heuristic lower bounds (`heuristic1021.py`, simulated annealing) are
  labelled heuristic and only used as constructions.
- Clean-copy run: see `run.sh` / `clean_copy.log`.

## Novelty check (2026-12-26, before computing; repeated before publishing)

Web searches located no exact table of ex(n, G4) and no OEIS sequence for
it; erdosproblemaday #1021 records the asymptotic theorem as proved
(Conlon–Lee/Janzer) with Lean formalisation. Zenodo/DataCite searches by
problem number located no small-values deposit (not a priority proof).

## Reproduce

```
./run.sh
```
