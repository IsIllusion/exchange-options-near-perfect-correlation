# Formal verification guide

The file [Exchange.lean](Exchange.lean) uses Lean 4.24.0 and `Init`. The standard release suffices. Run from the repository root with the version in [lean-toolchain](../lean-toolchain).

```shell
lean --trust=0 -DwarningAsError=true formal/Exchange.lean
python formal/check.py
```

The second command runs the first and checks one axiom report for every named theorem. Pass `--lean PATH` if the pinned binary is outside PATH. It writes [lean_check.json](../results/lean_check.json), including the source hash with normalised line endings. The report includes 74 named declarations, including supporting lemmas. The only permitted dependencies are the standard Lean principles `propext`, `Classical.choice` and `Quot.sound`. The file contains no custom axioms, placeholders or native evaluation proofs.

## Distribution and integrity

[The workflow](../.github/workflows/verify.yml) retrieves the full [Lean 4.24.0 Windows zip](https://github.com/leanprover/lean4/releases/tag/v4.24.0). It checks the SHA-256 recorded in the [official asset metadata](https://api.github.com/repos/leanprover/lean4/releases/tags/v4.24.0), extracts to a fresh directory, then compares the 1,764 files of the local core with that distribution via a sorted SHA-256 manifest. No local file paths are part of the manifest. The workflow uses that complete distribution for the proof check and compares the resulting JSON with the committed report. You can also use `python formal/verify_bundle.py --archive PATH --extract-to NEW_DIRECTORY`. The `--core DIRECTORY` mode checks just the component fingerprint.

## What to compare with the paper

The algebraic identities hold in an arbitrary commutative ring. The inequalities additionally assume a compatible linear order. No specialisation to a finite sample of rational or floating-point inputs is used.

| Manuscript | Declaration | Mathematical content and boundary |
|---|---|---|
| Section 3, Proposition 2 | `variance`, `fourth_term` | The spread variance and fourth even-moment polynomial after substituting $h^2=q b$. A biased centred cumulant has additional terms. |
| Lemma 1 | `mass`, `coeff`, `moment_step`, `sign_spectrum` | A recursive sum over all four branches and elementary symmetric products proves the mixed moment formula in Appendix E for every step count and pair of orders. The coefficient on the diagonal is a Pascal coefficient times $2^m(1-2q)^r$. The paper converts this to the orthonormal count matrix. |
| Theorem 3 | `total_swap`, `swap_price`, `step_det` | Finite sums of arbitrary terminal payoffs agree for any two tables with common second-asset support. The one-step determinant is computed with the denominator cleared. Odd-step factorisation and the first-date call limit are paper arguments. |
| Equations (20) and (52) | `geom_closed`, `geom_bounds`, `lift_loss` | Finite geometric series, the two upper estimates and the lower estimate after clearing the denominator, and the identity for lost energy. The conditional expectation interpretation is in the paper. |
| Theorem 4, (49) | `placement_bound` | Given the cost comparison at the selected step, placement equations and alignment, derive the squared rank gap. Construction of the functionals and validity of the external comparison are outside the file. |
| Theorem 4, before (50) | `rectangle_overlap` | From retained target energy between $(1+d)E/2$ and $E$ and squared loss at most $d^2 E$, obtain overlap at least $(1-d)E/2$ for $d>0$. The list ranges over all entries in the rectangle. The weight maps, tail estimate and cosine normalisation are paper arguments. |
| Proposition 1, (22) | `cauchy`, `diagonal_contraction`, `mode_bound`, `width_from_modes` | For two lists of supplied unit singular directions, bounded matching weights, mode counts, energy cap and expanded loss inequality, prove $(1-d^2)E\le 2rK^2$. In Lean, `k2` denotes $K^2$. The paper identifies these inputs using the SVD on the two cuts. |
| First-date payoff | `monitoring_moment`, `power_gap`, `finite_price_bound`, `monitoring_call` | The four-branch recursion gives the exact second moment and a finite upper bound on the squared normalised call price. In Lean the positive-part payoff is covered by the more general condition that its value equals either zero or the difference on each path. The bound keeps the unnormalised mass factors. |
| Theorem 2(iv) | `moving_strike_criterion` | Combines the regular and one-jump equivalences on arbitrary index sets. Both equivalences and the two scale-separation implications are assumptions. This verifies the selection argument for oscillating sequences. |
| Theorem 4, (21) | `crossing_lower_limit`, `crossing_upper_limit`, `crossing_limit` | Uses growth, rounding, the positive-gap placement comparison and a relative upper bound for padded dimensions. The two inequalities for every positive multiplier amount to convergence of the log-width ratio to one over the reals. It does not construct the comparison or the upper approximation. |
| Lemma 5 and Theorem 8 | `weighted_relabelling` | Proves existence of a budget-preserving choice for any finite family that covers each row once from each initial label. The four-axis action, dropping empty coordinates, and Pei's flat theorem are supplied in the paper. |
| Theorem 5, (27) and (51) | `size_window`, `finite_threshold`, `spectral_threshold`, `two_thresholds` | For every positive integer power the two eventual threshold tests are equivalent. Only eventual $0\le q_n\le1/2$ is required. In this row `Negligible f g` means $Cf_n<g_n$ eventually for every $C>0$ and `Escapes` means eventual exceedance of each positive constant. |
| Equation (28) | `cubic_scale` | Denominator-free finite identity for the factor 64 in Appendix E. The passage to limits uses Theorems 1 and 2 in the paper. |

## Terminal preservation and the joint result

| Manuscript | Declaration | Scope |
|---|---|---|
| Lemma 2, equations (23)–(24) | `repair_price` | Given any retained array and any residual, swapping only the residual's final two indices leaves the sum against any payoff of the two totals unchanged. The lists on the swapped axes must coincide. |
| Equation (25) | `repair_loss` | The squared difference from a permuted residual equals twice the energy minus twice the overlap. Identifying the coincident modes and bounding the ranks are paper steps. |
| Lemma 2 | `repair_budget` | Once orthogonality gives the same added energy to numerator and denominator, the squared budget is preserved for a cap of at least one. |
| Theorem 5, equation (4) | `joint_price_bound` | Two pointwise error bounds with common tolerance imply a bound twice as large between the reference prices. The paper takes suprema and applies the analytic price criteria. |

## Midpoint exchange and the additional strip

| Manuscript | Declaration | Scope |
|---|---|---|
| Equations (29) and (33) | `total_sub`, `total_right`, `outer_sum`, `early_residual`, `strip_marginal` | Summing the two late axes annihilates the swapped residual given its matched row masses. The original retained terms have the asserted marginal given late mass one. |
| Theorem 6, equation (32) | `threshold_layer`, `threshold_square`, `exchange_layers`, `layered_tail_nonneg` | The finite sum against a centred column factors through threshold sums. A supplied finite layer decomposition yields the product identity. Equal columns give squares with nonnegative weights. |
| Equations (30)–(31) | `masked_tail`, `spectral_increment` | Tail inequality against the full sum when each weight is either zeroed or no larger than the cutoff. The increment gives the Laplace numerator. The limiting transform and its inversion are analytic arguments. |
| Theorem 7, equation (34) | `mixed_tail` | Finite Cauchy inequality with the nonnegative layer and spectral weights absorbed into the vectors. The paper changes the threshold scale, inserts the second-moment bound and chooses the cutoff. |
| Corollary 3 | `contract_factors` | Contracting both late indices preserves the length of a supplied factor list. The paper uses this twice, the rank of the target and the width theorems. |

The construction of the breakpoint partition, identification of the Krawtchouk coordinates with those layers, the weak convergence and the complementary error function evaluation remain in the paper.

## Scope

The underlying probability limits, the existence of an SVD, the spectral comparison in arithmetic tensor geometry and the exact crossing constructions remain outside the machine-checked proof. The rank limit is checked conditional on the hypotheses above. The algebraic inputs are hypotheses in the relevant declarations. The script checks the Lean file and the recorded dependencies. It cannot establish that the manuscript uses each lemma correctly, that an empirical model is appropriate or that the results have priority.

The numerical experiments run separately through [code/atg.py](../code/atg.py), [code/repair.py](../code/repair.py), [code/midpoint.py](../code/midpoint.py) and [code/weighted.py](../code/weighted.py). They include degenerate correlations and test actual count arrays. They do not enter the Lean proofs.
