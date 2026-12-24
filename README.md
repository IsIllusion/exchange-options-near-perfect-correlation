# Exchange Options near Perfect Correlation

*Pricing error and the cost of preserving two-date information*

[IsIllusion](https://github.com/IsIllusion) · Working paper · 24 December 2026 · Version 1.2.0

[**Read the paper (PDF)**](output/pdf/Exchange_Options_near_Perfect_Correlation.pdf) · [LaTeX](paper.tex) · [中文研究摘要](研究发现.md) · [Lean proofs](formal/README.md) · [How to cite](#how-to-cite) · [Reproduce the experiments](#reproduction) · [MITNC-1.0](LICENSE)

How fine must a four-branch tree be to price an exchange option accurately, and what rank does it take to preserve that price when a midpoint observation matters?

The two signs disagree with probability $q=(1-\rho)/2$ per step. Assume the individual total volatilities stay bounded above and away from zero, with $(v_1-v_2)^2=O(q)$ as $q\to0$. We require the same compressed table to track both the tree and the Gaussian benchmark, using the benchmark as the denominator for both comparisons.

| Price test | Necessary and sufficient grid condition | Sharp width with midpoint monitoring |
|---|---|---|
| Uniform on a fixed number of spread standard deviations around the forward | $nq\to\infty$ | $(1/q)^{\sqrt{2}+o(1)}$ |
| One fixed positive log strike | $nq^3\to\infty$ | $(1/q)^{\sqrt{2}+o(1)}$ |

The last column requires a fixed relative tolerance in the weighted two-date norm of equation (15), with a sum on two specified matrix cuts. With bounded cancellation the width has order $q^{-2}$ in both rows. Theorems 1 and 2 give the pricing conditions for this branch law, including other volatility gaps and moving strikes under the stated assumptions. Theorem 5 proves the joint result.

## How the two parts fit together

* **Why terminal prices alone do not imply the bound.** For equal blocks, swapping the two blocks of one asset preserves every terminal expectation at rank one on the second cut. It also destroys the first-date correlation. At 256 steps the median swapped-to-original price ratio for an exchange fixed halfway through the tree was 30.45 in the 16 ECB USD/HKD calibrations.
* **Where the lower bound enters.** Theorem 4 applies the [shared-label comparison](https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf) and [exact crossing construction](https://github.com/openai/math/blob/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/paper.pdf) to the monitored count law. Either price criterion forces the effective spectral size of a half block to be asymptotic to $1/(4q)$. The excluded cut already has rank one.
* **Why the same width suffices.** Lemma 2 retains a square of leading modes and swaps only the residual. This restores every terminal price at a cost of at most two extra ranks on the second cut for equal blocks. Theorem 5 also handles an odd final step. The construction allows signed weights. A four-step counterexample in Section 7.1 explains the distinction from a tradable martingale model.

[Table 5 and its 192 comparisons](results/repair_fx.csv) use annual historical covariance inputs. In the ECB USD/HKD sample, the median ratio at log strike 0.01 was 1.6187 on the tree, 0.9569 after truncation, and 1.6187 after correction. Agreement with the benchmark can conceal a compression error. All premiums are model outputs. The rank bounds concern this representation and give no lower bound on the runtime of European pricing.

![Three correlation paths and a comparison of two trees with the same covariance](figures/wing.png)

Appendix B changes the branch law while keeping log covariance fixed. Appendix C gives the geometric reduction and Theorem 6 on growing cancellation budgets, using [Pei's flat construction](https://peabrane.github.io/files/crossing-cancellation.html). See [480 shift tests](results/weighted_shifts.csv) and Table 6. This working paper has not undergone external peer review.

[Lean 4.24.0](formal/Exchange.lean) verifies 61 named results including finite price preservation for arbitrary signed residuals, the permuted loss identity and the spectral threshold equivalence. The full probability estimates and the ATG construction remain paper or external inputs. See [Appendix E and the verification guide](formal/README.md) and [GitHub Actions](https://github.com/IsIllusion/exchange-options-near-perfect-correlation/actions/workflows/verify.yml).

Earlier snapshots remain available for [version 1.1.0](https://github.com/IsIllusion/exchange-options-near-perfect-correlation/tree/df60c6a5b738781653d5d00e9faf38c8fd2e3728) and [version 1.0.0](https://github.com/IsIllusion/exchange-options-near-perfect-correlation/tree/0b57b4f4ef8f00722ed94626e7069496f8290ebd).

## How to cite

If you refer to the theorems, numerical methods or experimental results, please cite the paper. For replication, also record the Git commit you used.

> IsIllusion (2026). *Exchange Options near Perfect Correlation: Pricing error and the cost of preserving two-date information*. Working paper, version 1.2.0, 24 December 2026. [GitHub](https://github.com/IsIllusion/exchange-options-near-perfect-correlation).

[Download BibTeX](citation.bib) · [Citation File Format](CITATION.cff)

```bibtex
@unpublished{IsIllusion2026ExchangeOptions,
  author = {{IsIllusion}},
  title  = {Exchange Options near Perfect Correlation: Pricing Error and the Cost of Preserving Two-Date Information},
  year   = {2026},
  month  = dec,
  note   = {Working paper, version 1.2.0, 24 December 2026},
  url    = {https://github.com/IsIllusion/exchange-options-near-perfect-correlation}
}
```

如引用本文定理、证明或数值结果，请使用以上工作论文条目。复制实验时，请同时注明所用的 Git 提交编号。原始汇率数据请另行注明欧洲央行和美联储的来源。

## Experiments

| Check | Evidence |
|---|---|
| Local price curve and strike alignment | [Local ratios](results/local.csv) · [Grid phases](results/phase.csv) |
| Five distant-strike regimes and a change of basis | [Tail paths](results/tails.csv) · [Unequal volatilities](results/unequal.csv) |
| Single-jump counterexamples | [Comparator-based strikes](results/one_jump.csv) · [Explicit construction](results/explicit_jump.csv) |
| Historical FX calibrations, 2010–2025 | [576 price comparisons](results/fx_prices.csv) · [Annual summaries](results/fx_summary.csv) |
| Two-date law and terminal pricing | [55 small cases](results/atg_small.csv) · [144 annual grid checks](results/atg_fx.csv) · [48 interim claims](results/atg_monitor.csv) · [Table 4](results/atg_summary.csv) |
| Terminal preservation under monitoring | [270 dense tests](results/repair_small.csv) · [192 calibrated prices](results/repair_fx.csv) · [Code](code/repair.py) |
| Machine-checked finite results | [Source](formal/Exchange.lean) · [Verification guide](formal/README.md) · [Axiom reports](results/lean_check.json) |
| Independent numerical checks | [33 saddlepoint tests](results/saddle_audit.csv) · [Price and input checks](results/checks.json) |

The [proof audit](audit.md) links each claim to its assumptions and counterexamples. The [literature review](literature.md) discusses prior work and limitations of the novelty assessment.

## Reproduction

The tested environment was Python 3.10.9, NumPy 2.2.6, Matplotlib 3.10.9 and pdfLaTeX from TeX Live 2025. The Python dependencies are pinned in [requirements.txt](requirements.txt). In a Python environment of your choice, run these commands from the repository root.

```shell
python -m pip install -r requirements.txt
python code/verify.py
python code/audit.py
python code/figures.py
python code/atg.py
python code/weighted.py
python code/repair.py
python code/check_tables.py
```

Use Python without the optimisation flag so assertions remain active. After installation, the scripts run offline and write into the local results and figures directories. No random seeds or market subscriptions are required. The search logs are retained research records, independent of the numerical scripts.

### Verify the Lean proofs

Use the release pinned in [lean-toolchain](lean-toolchain). No mathlib download is required. With Lean 4.24.0 available locally, run `python formal/check.py`. To specify another executable location, use `python formal/check.py --lean PATH`. The script checks the version, treats Lean warnings as errors, audits each theorem's reported dependencies and writes the report. The Python pricing experiments are independent of this step.

### Compile the paper

All figures are included. In PowerShell, run the following commands from the repository root.

```powershell
New-Item -Path tmp/pdfs -ItemType Directory -Force | Out-Null
New-Item -Path output/pdf -ItemType Directory -Force | Out-Null
pdflatex -halt-on-error -interaction=nonstopmode -output-directory=tmp/pdfs paper.tex
pdflatex -halt-on-error -interaction=nonstopmode -output-directory=tmp/pdfs paper.tex
pdflatex -halt-on-error -interaction=nonstopmode -output-directory=tmp/pdfs paper.tex
Copy-Item -LiteralPath tmp/pdfs/paper.pdf -Destination output/pdf/Exchange_Options_near_Perfect_Correlation.pdf
```

The bibliography is included in the TeX source. There is no BibTeX step. The paper's rounded tables and figure references are typeset in the source. The table check verifies the numerical entries against the files. Results should agree up to ordinary floating-point and rendering variations.

## Data provenance

Both snapshots are local copies of previously collected public historical series, dated 21 December 2026. The daily sample is 31 December 2009 through 31 December 2025. The scripts verify SHA-256, the date endpoints, uniqueness and sorting, joint missingness, positivity and agreement of the two spread-variance computations. Exact digests are in [checks.json](results/checks.json).

* [ECB extract](data/ecb.csv) from the [ECB historical archive](https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip). USD, HKD and GBP are currency units per EUR. Convert to EUR log returns by negating log differences.
* [H.10 extract](data/h10.csv) from Federal Reserve historical tables for [USD per EUR](https://www.federalreserve.gov/releases/h10/hist/dat00_eu.htm) and [HKD per USD](https://www.federalreserve.gov/releases/h10/hist/dat00_hk.htm). Drop jointly blank rows, multiply the two series to obtain HKD per EUR, then negate the log differences.

Each source uses its own dates. No winsorisation, annual selection, missing-day interpolation or filtering based on the pricing error is performed. A one-year covariance is the sample covariance of daily returns times 252. These are paired model comparisons based on historical covariance. No observed exchange-option premiums are used.

## Output guide

| File in results | Interpretation |
|---|---|
| local.csv | Local strike ratios at half an expected disagreement, including the matched point |
| phase.csv | Strike phase in units of a lattice step. The predicted column is the finite-row quartic expression. Its limit is common across phases. |
| tails.csv | Five paths for equal volatilities, with natural log prices and rotated control. Negative infinity in the rotated column at q = 1/n is exact because the largest possible log spread equals the strike. |
| unequal.csv | Opposite signs of the volatility gap with a common nonunit boundary |
| one_jump.csv | Strikes chosen using the Gaussian comparator alone. The step column equals k times the square root of n. |
| explicit_jump.csv | Closed-form strikes with a one-event contribution and an upper bound on the missing ratio. No high-step tree simulation. |
| fx_prices.csv | 576 annual comparisons. The tags 50_log_bp and 100_log_bp denote log strikes 0.005 and 0.01. Values in bp are normalised price differences times 10,000. |
| fx_summary.csv | Separate annual medians, ranges and counts above one. Each ratio is computed before taking the median. |
| saddle_audit.csv | 33 independent transform checks. The berry_scale column omits the universal constant of the Berry–Esseen bound. |
| atg_small.csv | Exact terminal count comparison, both boundary correlations, pricing spans and intermediate covariances |
| atg_fx.csv | Block energy, first-cut rank and lower bound under a unit cancellation budget for every annual calibration and grid |
| atg_monitor.csv | Original and swapped expectations for an exchange payoff fixed halfway through a 256-step tree |
| atg_summary.csv | Table 4 with each statistic aggregated separately across years |
| repair_small.csv | Both ranks, loss and maximum terminal discrepancy for every cutoff on the small grids, including odd horizons |
| repair_fx.csv | Direct, truncated and corrected prices at 256 steps, the chosen width and both weighted errors for Table 5 |
| weighted_shifts.csv | All 12 finite examples, including shifts, ranks and the before-projection average of the squared budget |
| lean_check.json | Normalised proof-source digest and Lean dependencies for 61 named declarations |
| checks.json | Numerical comparisons and data checks |
| search_queries.csv, source_lookups.csv | Discovery queries and locator attempts. See literature.md for the scope of the search. |

Direct finite sums can contain rounded inputs, truncation and machine error. The comparisons are deterministic diagnostics. See Appendix D for tail evaluation and truncation bounds.

## License and data attribution

The original manuscript, documentation, software, figures and original experimental outputs are distributed under the [MIT + NO CLAUDE License (MITNC-1.0)](LICENSE), using the [upstream template](https://github.com/the-shop/mitnc). The license excludes Anthropic and other parties and uses defined in Section 2. Retain the required notices and exclusions when redistributing covered work. The custom SPDX identifier is `LicenseRef-MITNC-1.0`.

The third-party rates in [data/](data/) retain their source terms. See the [data attribution and reuse notes](data/README.md). Bibliographic references and external resources remain with their respective rightsholders.
