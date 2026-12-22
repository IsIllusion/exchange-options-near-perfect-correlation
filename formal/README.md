# Formal verification guide

The file [Exchange.lean](Exchange.lean) uses Lean 4.24.0 and `Init`. The standard release suffices. Run from the repository root with the version in [lean-toolchain](../lean-toolchain).

```shell
lean --trust=0 -DwarningAsError=true formal/Exchange.lean
python formal/check.py
```

The second command runs the first and checks one axiom report for every named theorem. Pass `--lean PATH` if the pinned binary is outside PATH. It writes [lean_check.json](../results/lean_check.json), including the source hash with normalised line endings. The report includes 29 named declarations, including supporting lemmas. The only permitted dependencies are the standard Lean principles `propext`, `Classical.choice` and `Quot.sound`. The file contains no custom axioms, placeholders or native evaluation proofs.

## What to compare with the paper

The identities hold in an arbitrary commutative ring. The inequalities additionally assume a compatible linear order. No specialisation to a finite sample of rational or floating-point inputs is used.

| Manuscript | Declaration | Mathematical content and boundary |
|---|---|---|
| Section 3, Proposition 1 | `variance`, `fourth_term` | The spread variance and fourth even-moment polynomial after substituting $h^2=q b$. A biased centred cumulant has additional terms. |
| Lemma 3 | `mass`, `coeff`, `moment_step`, `sign_spectrum` | A recursive sum over all four branches and elementary symmetric products proves the mixed moment formula in Appendix B for every step count and pair of orders. The coefficient on the diagonal is a Pascal coefficient times $2^m(1-2q)^r$. The paper converts this to the orthonormal count matrix. |
| Theorem 3 | `total_swap`, `swap_price`, `step_det` | Finite sums of arbitrary terminal payoffs agree for any two tables with common second-asset support. The one-step determinant is computed with the denominator cleared. Odd-step factorisation and the first-date call limit are paper arguments. |
| Equations (28)–(29) | `geom_closed`, `geom_bounds`, `lift_loss` | Finite geometric series, the two upper estimates and the lower estimate after clearing the denominator, and the identity for lost energy. The conditional expectation interpretation is in the paper. |
| Theorem 4, (31) | `placement_bound` | Given the cost comparison at the selected step, placement equations and alignment, derive the squared rank gap. Construction of the functionals and validity of the external comparison are outside the file. |
| Theorem 4, before (32) | `rectangle_overlap` | From retained target energy between $(1+d)E/2$ and $E$ and squared loss at most $d^2 E$, obtain overlap at least $(1-d)E/2$ for $d>0$. The list ranges over all entries in the rectangle. The weight maps, tail estimate and cosine normalisation are paper arguments. |
| Proposition 3, (33) | `cauchy`, `diagonal_contraction`, `mode_bound`, `width_from_modes` | For two lists of supplied unit singular directions, bounded matching weights, mode counts, energy cap and expanded loss inequality, prove $(1-d^2)E\le 2rK^2$. In Lean, `k2` denotes $K^2$. The paper identifies these inputs using the SVD on the two cuts. |
| Corollary 3 | `cubic_scale` | Denominator-free finite identity for the factor 64 in Appendix B. The passage to limits uses Theorems 1 and 2 in the paper. |

## Scope

The probabilistic convergence results, the existence of an SVD, the spectral comparison in arithmetic tensor geometry, the exact crossing construction and the asymptotic width statement remain outside the machine-checked proof. The algebraic inputs are hypotheses in the relevant declarations. The script checks the Lean file and the recorded dependencies. It cannot establish that the manuscript uses each lemma correctly, that an empirical model is appropriate or that the results have priority.

The numerical experiments run separately through [code/atg.py](../code/atg.py). They include degenerate correlations and test actual count arrays. They do not enter the Lean proofs.
