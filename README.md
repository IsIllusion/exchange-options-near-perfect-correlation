# Exchange Options near Perfect Correlation

*Pricing error and the cost of preserving two-date information*

**Chen Xin, OpenAI**

**Project status** · Completed on 24 December 2026 · Version 1.3.1

[**Read the final paper (PDF)**](output/pdf/Exchange_Options_near_Perfect_Correlation.pdf) · [LaTeX](paper.tex) · [中文研究摘要](研究发现.md) · [Lean proofs](formal/README.md) · [How to cite](#how-to-cite) · [Reproduce the experiments](#reproduction) · [MITNC-1.0](LICENSE)

A pricing table can preserve **every terminal price** and still misprice the same exchange fixed halfway to maturity. The paper derives the midpoint bias and shows how to correct it without increasing the leading rank exponent under the stated two-cut constraint.

The completed project includes the 36-page manuscript, replication code, archived results and Lean proofs for 74 named results. The OpenAI credit reflects assistance from ChatGPT and Codex. The manuscript has not undergone external peer review.

## Main findings

[Section 8](output/pdf/Exchange_Options_near_Perfect_Correlation.pdf#page=12) derives the midpoint bias and the correction. [Tables 6–8](output/pdf/Exchange_Options_near_Perfect_Correlation.pdf#page=19) test the construction and compare its computational cost.

The two signs disagree with probability $q=(1-\rho)/2$ per step. Assume the individual total volatilities stay bounded above and away from zero, with $(v_1-v_2)^2=O(q)$ as $q\to0$. We require the same compressed table to track both the tree and the Gaussian benchmark, using the benchmark as the denominator for both comparisons.

| Price test | Necessary and sufficient grid condition | Sharp width with midpoint monitoring |
|---|---|---|
| Uniform on a fixed number of spread standard deviations around the forward | $nq\to\infty$ | $(1/q)^{\sqrt{2}+o(1)}$ |
| One fixed positive log strike | $nq^3\to\infty$ | $(1/q)^{\sqrt{2}+o(1)}$ |

The last column requires a fixed relative tolerance in the weighted two-date norm of equation (15), with a sum on two specified matrix cuts. With bounded cancellation the width has order $q^{-2}$ in both rows. Theorems 1 and 2 give the pricing conditions for this branch law, including other volatility gaps and moving strikes under the stated assumptions. Theorem 5 covers terminal prices under a two-date norm constraint. Theorem 7 adds the local midpoint curve to either row.

## How the two parts fit together

* **Why terminal prices alone do not imply the bound.** For equal blocks, swapping the two blocks of one asset preserves every terminal expectation at rank one on the second cut. It also destroys the first-date correlation. At 256 steps the median swapped-to-original price ratio for an exchange fixed halfway through the tree was 30.45 in the 16 ECB USD/HKD calibrations.
* **Where the lower bound enters.** Theorem 4 specialises [Pei’s weighted crossing estimate, (5)–(6)](https://peabrane.github.io/files/pei-2026-crossing-cancellation.pdf#page=7) using the [shared-label comparison](https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf) and [exact crossing construction](https://github.com/openai/math/blob/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/paper.pdf) to the monitored count law. Either price criterion forces the effective spectral size of a half block to be asymptotic to $1/(4q)$. The excluded cut already has rank one.
* **Why the same width suffices.** Lemma 2 retains a square of leading modes and swaps only the residual. This restores every terminal price at a cost of at most two extra ranks on the second cut for equal blocks. Theorem 5 also handles an odd final step. The construction allows signed weights. A four-step counterexample in Section 7.1 explains the distinction from a tradable martingale model.

[Table 5 and its 192 comparisons](results/repair_fx.csv) use annual historical covariance inputs. In the ECB USD/HKD sample, the median ratio at log strike 0.01 was 1.6187 on the tree, 0.9569 after truncation, and 1.6187 after correction. Agreement with the benchmark can conceal a compression error. All premiums are model outputs. The rank bounds concern this representation and give no lower bound on the runtime of European pricing.

![Three correlation paths and a comparison of two trees with the same covariance](figures/wing.png)

### Midpoint error and a finite remedy

For $n=2a$, summing away the late counts leaves exactly the first $d$ modes of the paired early law. The terminal correction vanishes under this operation.

* **Theorem 6** gives the limiting equal-volatility ATM overpricing at scale $t=\lim(-\log\rho)d$. It equals $e^{-t}/\sqrt{\pi t}-\operatorname{erfc}(\sqrt t)$ for $0<t<\infty$. At the sufficient cutoff for a 25% monitoring tolerance it is **0.748925% of the tree premium**. The sign can reverse off the money. This is a statement about the specified construction.
* **Theorem 7** retains degrees $d\le r<D$ with late degree zero. It costs at most $D-d$ additional first-cut terms and one additional crossed term beyond the old correction, for equal blocks. Equation (36) sets $D$ in advance for an interval of log strikes and unequal volatilities. [An implementation](code/midpoint.py) uses only input parameters and a Gaussian price.
* **Corollary 3** requires the full early joint marginal in addition to the terminal totals. Contraction forces $2R\ge a+1$. On fixed-strike accurate grids the required width has order $n$ with or without a fixed cancellation cap.

At 4,194,304 steps on $q=n^{-1/4}$ the [midpoint overpricing](results/midpoint_path.csv) falls from 0.639299% to 0.000568% of the original tree premium after the strip is added. In [240 calibrated midpoint prices](results/midpoint_fx.csv), the finite rule selects the full early marginal in all 32 USD/HKD source-years and in none of the 16 USD/GBP years. The denominator in that experiment is the Gaussian premium. Restoring the original price can leave a substantial tree error.

### Which calculation needs the two cuts?

If a factor must pair one early state and one later return, there are two ways to pair the four counts. One groups the paths by asset. The other links an early trigger to the other asset’s later return. A single cut needs order $s_n^2$ terms for the monitored law, where $s_n=\sum_{r=0}^{\lfloor n/2\rfloor}\rho^{2r}$. Mixing the cuts is necessary to improve that exponent. The improvement requires growing cancellation. If same-period factors are allowed, the exact independent-block formula has rank one. It was the fastest method in the [1,296-query comparison](results/query_cost.csv). The implemented strip uses the explicit bounded construction. The unrestricted exponent is an existence result.

Appendix B changes the branch law while keeping log covariance fixed. Appendix C gives the geometric reduction and Theorem 8 on growing cancellation budgets, using [Pei's flat construction](https://peabrane.github.io/files/crossing-cancellation.html). See [480 shift tests](results/weighted_shifts.csv) and Table 9.

[Lean 4.24.0](formal/Exchange.lean) verifies 74 named results including finite price preservation for arbitrary signed residuals, threshold layer summation, the masked spectral bound and contraction of separated terms. The full probability estimates and the ATG construction remain paper or external inputs. See [Appendix E and the verification guide](formal/README.md) and [GitHub Actions](https://github.com/IsIllusion/exchange-options-near-perfect-correlation/actions/workflows/verify.yml).

Version 1.3.1 finalises the byline, citation metadata and project status. The mathematical results, experiments and Lean proofs are unchanged from [version 1.3.0](https://github.com/IsIllusion/exchange-options-near-perfect-correlation/tree/7630c091e76ebac95c737c53c2b25a16b31314b7).

The [internal review and independent checks](review/v1.2.0/README.md) refer to the [previous version 1.2.0](https://github.com/IsIllusion/exchange-options-near-perfect-correlation/tree/204a3ac1ace4b448e1fb57871861ca9f44a0e977). Earlier snapshots remain available for [version 1.1.0](https://github.com/IsIllusion/exchange-options-near-perfect-correlation/tree/df60c6a5b738781653d5d00e9faf38c8fd2e3728) and [version 1.0.0](https://github.com/IsIllusion/exchange-options-near-perfect-correlation/tree/0b57b4f4ef8f00722ed94626e7069496f8290ebd).

## How to cite

If you refer to the theorems, numerical methods or experimental results, please cite the paper. For replication, also record the Git commit you used.

> Chen Xin and OpenAI (2026). *Exchange Options near Perfect Correlation: Pricing error and the cost of preserving two-date information*. Final manuscript, version 1.3.1, 24 December 2026. [GitHub](https://github.com/IsIllusion/exchange-options-near-perfect-correlation).

[Download BibTeX](citation.bib) · [Citation File Format](CITATION.cff)

```bibtex
@unpublished{ChenOpenAI2026ExchangeOptions,
  author = {{Chen Xin} and {OpenAI}},
  title  = {Exchange Options near Perfect Correlation: Pricing Error and the Cost of Preserving Two-Date Information},
  year   = {2026},
  month  = dec,
  note   = {Final manuscript, version 1.3.1, 24 December 2026},
  url    = {https://github.com/IsIllusion/exchange-options-near-perfect-correlation}
}
```

如引用本文定理、证明或数值结果，请使用以上定稿的引用信息。复制实验时，请同时注明所用的 Git 提交编号。原始汇率数据请另行注明欧洲央行和美联储的来源。

## Experiments

| Check | Evidence |
|---|---|
| Local price curve and strike alignment | [Local ratios](results/local.csv) · [Grid phases](results/phase.csv) |
| Five distant-strike regimes and a change of basis | [Tail paths](results/tails.csv) · [Unequal volatilities](results/unequal.csv) |
| Single-jump counterexamples | [Comparator-based strikes](results/one_jump.csv) · [Explicit construction](results/explicit_jump.csv) |
| Historical FX calibrations, 2010–2025 | [576 price comparisons](results/fx_prices.csv) · [Annual summaries](results/fx_summary.csv) |
| Two-date law and terminal pricing | [55 small cases](results/atg_small.csv) · [144 annual grid checks](results/atg_fx.csv) · [48 interim claims](results/atg_monitor.csv) · [Table 4](results/atg_summary.csv) |
| Terminal preservation under monitoring | [270 dense tests](results/repair_small.csv) · [192 calibrated prices](results/repair_fx.csv) · [Code](code/repair.py) |
| Midpoint pricing | [15 paths and cutoffs](results/midpoint_path.csv) · [498 dense checks](results/strip_small.csv) · [200 unequal-volatility comparisons](results/midpoint_unequal.csv) · [240 FX comparisons](results/midpoint_fx.csv) |
| Query cost | [Six implementations](code/query_cost.py) · [Numerical payloads, errors and timings](results/query_cost.csv) |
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
python code/midpoint.py
python code/query_cost.py
python code/check_tables.py
python review/v1.2.0/check.py
python review/v1.2.0/fx_audit.py
```

Use Python without the optimisation flag so assertions remain active. After installation, the scripts run offline and write into the local results and figures directories. No random seeds or market subscriptions are required. The search logs are retained research records, independent of the numerical scripts.

The last two scripts repeat the pre-revision checks without importing the main pricing code. The query benchmark compares each method with a full four-dimensional cumulative sum. By default it verifies the archived allocations and errors, prints fresh timings and leaves the snapshot intact. Use `python code/query_cost.py --record` only to replace the timing record. The times printed in Table 8 refer to the archived run.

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
| midpoint_path.csv | Equal-volatility ATM error relative to the original tree before and after the strip, with the limiting bias |
| midpoint_fx.csv | Midpoint errors relative to the Gaussian denominator, five standardised strikes, one sufficient cutoff per year |
| midpoint_unequal.csv | Both signs of a volatility gap on even and odd grids, with the finite certificate |
| strip_small.csv | Dense checks of both marginal sums, ranks, loss and budget for every pair of cutoffs |
| query_cost.csv | Table 8, with logical array sizes, maximum digital errors and one host's batch timings |
| weighted_shifts.csv | All 12 finite examples, including shifts, ranks and the before-projection average of the squared budget |
| lean_check.json | Normalised proof-source digest and Lean dependencies for 74 named declarations |
| checks.json | Numerical comparisons and data checks |
| search_queries.csv, source_lookups.csv | Discovery queries and locator attempts. See literature.md for the scope of the search. |

Direct finite sums can contain rounded inputs, truncation and machine error. The comparisons are deterministic diagnostics. See Appendix D for tail evaluation and truncation bounds.

## License and data attribution

The original manuscript, documentation, software, figures and original experimental outputs are distributed under the [MIT + NO CLAUDE License (MITNC-1.0)](LICENSE), using the [upstream template](https://github.com/the-shop/mitnc). The license excludes Anthropic and other parties and uses defined in Section 2. Retain the required notices and exclusions when redistributing covered work. The custom SPDX identifier is `LicenseRef-MITNC-1.0`.

The third-party rates in [data/](data/) retain their source terms. See the [data attribution and reuse notes](data/README.md). Bibliographic references and external resources remain with their respective rightsholders.
