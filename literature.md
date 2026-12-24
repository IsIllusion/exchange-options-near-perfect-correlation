# Literature review and priority assessment

*Exchange Options near Perfect Correlation*  ·  Initial search 21 December 2026 · Revised 24 December 2026

## Verdict

The strongest defensible claim is a classification of **relative call prices for a specified triangular array**, with a complete treatment of moving strikes and explicit failures under changes to the assumptions. The probability ingredients have substantial prior art. No screened source stated either full criterion for this branch law. This finding does not certify worldwide priority.

| Claim in the paper | Closest overlap | Assessment |
|---|---|---|
| A Gaussian component plus a difference of Poisson counts | Skellam [9], Gan and Kolaczyk [10], classical normal approximation [20] | A standard limit mechanism. The quantitative coupling of both components for the normalised call, uniform over intensity, is the relevant formulation here. |
| Strict local discount at zero for positive jump share and finite intensity | Klebanov, Kakosyan and Volchenkova [11], Theorem 3.1 | Direct special case for positive finite intensity. At zero intensity the limit loses variance, which must be treated separately. |
| Uniform relative accuracy iff \(\eta/(1+nq)\to0\) | [8], [10], [11], [20] jointly | No matching theorem found. The converse needs only the forward price. A nonzero strike alone is insufficient. |
| Fourth-power normality zone and boundary correction | Döring, Jansen and Schubert [13], Féray, Méliot and Nikeghbali [14] | The probabilistic mechanism is known. The finite boundary is recoverable from [14] after computing the row transform and transferring to a call. An originality claim for the exponent alone would be weak. |
| Fixed \(k>0\), \(h^2=O(q)\), accuracy iff \(nq^3\to\infty\) | [6], [7], [12]–[18] | Closest sources handle parts. The converse includes two regimes where the small-tilt expansion fails. No exact option-price statement was located for this array. |
| Arbitrary \(k/w\to\infty\) with bounded positive \(k\) | Mijatović and Tankov [19], Proposition 2 and Corollary 4 | Jump versus diffusion competition is established. Both jump size and intensity vary here, and the benchmark uses total variance. The union of the two accuracy conditions is the narrower candidate contribution. |
| Rotation and a negative boundary exponent | Gamba and Trigeorgis [3], cumulant corrections [13] | A change of basis is established practice. The matched-covariance counterexample tests the scope of the cubic condition. |

## What was searched

The accompanying [query ledger](results/search_queries.csv) retains 75 distinct query strings from this review, including general web and arXiv discovery searches. The [locator log](results/source_lookups.csv) records 57 targeted open or find requests, including repeated checks at different locations and attempts that returned no match. Each count measures requests or query strings. A single paper may account for several lookups. Viewer line numbers record the retrieval location only. The theorem numbers below refer to the linked versions. Search results can change.

The screen covered journal and publisher pages, university repositories, arXiv preprints, public bibliographic records and a Chinese-language query. The principal query families were as follows.

| Topic | Selected query IDs | Exclusion test |
|---|---|---|
| Exchange options and correlated trees | 8–9, 14–20, 22–27, 35–36, 45–52, 58, 63–64 | Does the paper study a changing correlation and a relative price against a shrinking Margrabe value? |
| Gaussian, Poisson and Skellam limits | 3–7, 10–11, 18, 30–31, 55–56, 65–66, 71–72 | Does it approximate the full positive-part curve and give a converse in variance shares? |
| Cumulants, mod-phi theory and sharp deviations | 1–2, 12–13, 21, 28–33, 37, 53, 57, 59–61 | Is the result for a probability or an expectation? Is the tilt small? Which distribution needs to be non-lattice? |
| Option saddlepoints and jump crossovers | 34, 38–44, 62, 67–70, 73–75 | Is the payoff fixed under the scaling? Does the model allow two row-dependent jump parameters and the no-jump tail? |

A title, keyword hit or rewritten discovery snippet did not count as a theorem comparison. The closest results were checked in the primary texts where accessible. Background papers with abstract-level access were used only for the claims indicated below. This review did not use a licensed MathSciNet, Scopus, Web of Science or CNKI database search, an exhaustive citation graph or an independent human referee. Unindexed working papers, other languages, and results phrased purely in random-walk terminology remain material sources of uncertainty.

## Source-by-source comparisons

Bracket numbers match the manuscript. PDF links use the relevant version or page when available.

### Exchange options and lattice errors

1. [Margrabe (1978)](https://doi.org/10.1111/j.1540-6261.1978.tb03397.x). The continuous lognormal exchange benchmark. The forward normalisation absorbs the strike into the second asset. The comparator is established.
2. [Boyle, Evnine and Gibbs (1989)](https://ideas.repec.org/a/oup/rfinst/v2y1989i2p241-50.html). Abstract and publication record. A multivariate binomial approximation for multivariate claims. Our exact exponential normalisation and sign coupling are explicitly specified, with no assertion that every published branch rule is identical.
3. [Gamba and Trigeorgis (2007)](https://doi.org/10.1080/13504860701532237). Abstract and method summary. A basis transformation produces uncorrelated factors. This precedes the rotation idea. Proposition 3 compares two choices using a common collapsing covariance and a relative limit.
4. [Kao, Lyuu and Wen (2014)](https://doi.org/10.1016/j.amc.2014.01.173). Publisher summary and section extracts. Correlation coverage and feasibility of lattice transitions address a different question from relative convergence along a degenerating sequence.
5. [Chang and Palmer (2007)](https://doi.org/10.1007/s00780-006-0020-6). Bibliographic and abstract screen for binomial convergence and smoothing. Used for background on strike alignment. No general exclusion of its methods is claimed.
6. [Bock (2014), PDF page 34](https://d-nb.info/1058104284/34#page=34). Section 3.4.2, equation (3.12) and the sentence immediately afterwards. The common lattice, bounded higher moments and positive-definite covariance limit matter. In the original signs the small eigenvalue tends to zero. Under spread standardisation the third absolute moment of a step before time scaling grows as \(q^{-1/2}\) in the balanced regime. A direct invocation of this array result fails.
7. [Leduc and Palmer (2023)](https://www.mdpi.com/2227-9091/11/3/52). Section 3, hypothesis H1 immediately before Theorem 1. Each branch probability is uniformly separated from zero. With equal volatilities the outer probabilities under the second asset are \(q/(1+e^b)\) and \(qe^b/(1+e^b)\). Both vanish. This is a specific failed hypothesis. Other Edgeworth arguments may still apply.

### Local pricing

8. [Muhle-Karbe and Nutz, Theorem 3.1, equation (3.4)](https://arxiv.org/pdf/1006.2294#page=7). A local strike displacement on a square-root time scale yields a Gaussian positive-part limit under regularity of the martingale characteristics. Our row laws produce an additional finite-intensity component in standard deviation units.
9. [Skellam (1946), p. 296](https://doi.org/10.1111/j.2397-2335.1946.tb04670.x). Distributional identity for a difference of independent Poisson counts. No claim to a new count law.
10. [Gan and Kolaczyk, Theorem 2.2 and Section 3](https://arxiv.org/pdf/1708.04018#page=5). Stein factors and applications to differences of Poisson-like counts. An indicator-distance bound alone needs additional work for an unbounded linear call. Our proof couples signed counts cell by cell and controls the first absolute difference jointly with the common signs.
11. [Klebanov, Kakosyan and Volchenkova, Theorems 1.5 and 3.1](https://arxiv.org/pdf/1904.07604#page=7). The latter covers absolute moments of orders strictly between zero and two, including one, and equality only for the Gaussian at fixed variance. For finite positive intensity and positive share our limiting variable is symmetric, infinitely divisible, of variance one and non-Gaussian. The strict ATM inequality is therefore directly covered.

### Relative tails, call payoffs and the second route

12. [Chaganty and Sethuraman (1993)](https://doi.org/10.1214/aop/1176989136). Publication record and abstract. Strong large deviations and local limits provide context for exponential tilting. The proof in the manuscript directly checks the shrinking-interval estimate, so it does not require an unchecked local limit hypothesis.
13. [Döring, Jansen and Schubert, Section 2.1, Theorem 2.1 and Appendix A](https://arxiv.org/pdf/2102.01459#page=8). The Cramér–Petrov series corrects Gaussian tail probabilities. For a centred standardised sum the first even correction when skewness is negligible uses the fourth cumulant divided by 24. It would be incorrect to call that coefficient a new universal constant. The variable here is slightly skewed under the pricing measure, which is why the lower derivatives are bounded explicitly.
14. [Féray, Méliot and Nikeghbali, Theorem 4.3](https://arxiv.org/pdf/1304.2934#page=29) and [Proposition 4.14, equations (21)–(22)](https://arxiv.org/pdf/1304.2934#page=36). This is the closest identified antecedent for the critical scale. The reference distribution in Theorem 4.3 is Gaussian in our application, even when the row is lattice-valued. At a fixed positive boundary the tail multiplier is the limiting residue. Appendix A.6 of the paper reparameterises the strike to put it at level one and integrates over excesses up to a logarithmic cutoff. The general theorem then suffices for the entire finite-\(\lambda\) boundary. A divergent residue does not give the far-tail converse.
15. [Gao and Zhu, Proposition 11, especially part (ii)](https://arxiv.org/pdf/1903.06371#page=9). This is an important expectation-level precedent. It expands functions of the excess under a stated rate of mod-phi convergence and analytic growth requirements. Here only convergence of the model parameters is assumed. The exponential function in the scaled payoff also varies with the row. The transfer in Appendix A.6 uses a uniform sequence argument plus a Markov bound and avoids a rate assumption on the residue.
16. [Carr and Madan (2009)](https://www.risk.net/journal-of-computational-finance/2160341/saddlepoint-methods-for-option-pricing). Journal abstract and available text. A call is represented as a tail under the share measure using an independent exponential. This pre-empts any general claim that a call can first be handled by a single saddlepoint. The issue here is uniform relative accuracy under collapsing variance.
17. [Huang and Oosterlee (2011), Section 6, pp. 702–704](https://repository.tudelft.nl/file/File_dbe2cc53-3545-4c1d-961b-42949518a3d4?preview=1#page=11). Lattice modifications are derived for positive-part expectations of sums and convergence rates are discussed in an i.i.d. setting. The law of each summand changes in our sequence. A fixed-law error bound would require uniform estimates before it could identify a relative price limit here. Our Lemma 3 uses \(ts\epsilon_n\to0\) to make the lattice phase immaterial.
18. [Friz, Gerhold and Pinter, Theorem 2.5](https://arxiv.org/pdf/1604.01281#page=7) and [Theorems 6.2–6.3](https://arxiv.org/pdf/1604.01281#page=16). The refined result for moderate log strikes builds on density and local-volatility assumptions. A separate moment-generating-function route gives leading logarithmic asymptotics. The distinction matters because equal leading log rates can coexist with a nonunit price multiplier. Our shrinking-interval argument works with atoms.
19. [Mijatović and Tankov, Proposition 2](https://arxiv.org/pdf/1207.0843#page=7) and [Corollary 4](https://arxiv.org/pdf/1207.0843#page=10). The finite-variation expansion separates Gaussian and jump terms for moving log strikes. Logarithmic strike crossovers have precedent. Here a zero-disagreement tail with variance at most \(b_0q\) competes against a benchmark of variance \(A_nq\), where \(b_0<A\). The single-jump contribution scales as \(g\sqrt n q/2\). The explicit double logarithm in Appendix B.1 follows from comparing it to the Gaussian call prefactor.
20. [Ross, Theorem 3.2](https://arxiv.org/pdf/1109.1880#page=10). Independent-sum Wasserstein estimate in the preprint version. After standardisation the sign variables have bounded fourth moments. The corresponding bound is \(O(n^{-1/2})\).
21. [Shevtsova (2011)](https://arxiv.org/abs/1111.6554). Classical uniform Berry–Esseen control for i.i.d. summands. We apply it separately within each tilted row. Only the existence of a universal constant enters.

### Institutional context and input data

22. [Hong Kong Monetary Authority, 18 May 2005](https://www.hkma.gov.hk/eng/news-and-media/press-releases/2005/05/20050518-4/). Context for the currency pair. The analysis does not impose hard bounds on observed fixings.
23. [ECB series](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html) and [historical file](https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip). The supplied historical extract contains USD, HKD and GBP per EUR.
24. [Federal Reserve H.10 EUR](https://www.federalreserve.gov/releases/h10/hist/dat00_eu.htm) and [HKD](https://www.federalreserve.gov/releases/h10/hist/dat00_hk.htm). Official headings confirm USD per EUR and HKD per USD respectively. The two extracts are preserved in the replication folder and checked against SHA-256 hashes. The historical sample ends in 2025.

## Why the cubic exponent alone is a poor priority claim

Set \(T=(nq)^{1/4}\) when \(nq\to\infty\), and \(V=(L+w^2/2)/w\). The proof in Appendix A.6, with the scale \(T\) in place of \(y\), gives on compact complex sets

\[
e^{-u^2T^2/2}\mathbb E_2 e^{uTV}\to
\exp\{G^4u^4/(24A^2)\}.
\]

Indeed \(T/(w\sqrt n)=O(1/T)\), the fourth contribution is \(qg^4T^4/(24nw^4)\), and all lower-order drift errors vanish. The normality zone in [14] is consequently \(o(T)\) in standard deviations. For a fixed positive log strike, \(z^4/T^4=k^4/(A_n^2nq^3)\). This is the source of the cubic power. The transfer from a tail probability to a call and the two regimes of Appendix A.4 are logically separate. A failure of the usual Gaussian tail range does not, by itself, prove divergence or rule out isolated matches of a positive-part expectation.

## Suggested scope for a submission

Lead with the two distinct routes to relative accuracy and the necessity proof for each regime. Credit [11] for the strict absolute-moment inequality and [14] for the finite-boundary mechanism. Describe the historical examples as paired model evaluations. Avoid claims that all multivariate lattices require cubic growth, that exact covariance forces the same error, or that a single asymptotic condition establishes a finite tolerance. An external referee with expertise in precise deviations would be particularly useful for assessing whether the price-level classification is already implicit in more general results.

## Two-date extension, source check of 22 December 2026

This is a targeted source check for Section 6 and Appendix C. The original search logs cover the pricing project. They do not certify priority for the new two-date application.

* [32] Diaconis and Griffiths, [An introduction to multivariate Krawtchouk polynomials and their applications](https://arxiv.org/abs/1309.0112), provide context for diagonal expansions of bivariate distributions with multinomial margins. The paper gives a direct sign-product proof in the binomial case.
* [33] OpenAI, [Euclidean geometry in the asymptotic spectrum of tensors](https://github.com/openai/math/blob/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/build/curvature.tex#L17-L34). Theorem 4.1 at zero shift supplies exact decompositions on the two allowed cuts. The extension uses slightly larger alphabets and coordinate projections.
* [34] OpenAI, [Arithmetic tensor geometry](https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L2205-L2213). The existence statement in Theorem 5.8 and the real shared-label correlation comparison in Theorem 8.3 are inputs to (40). The local Lean file proves the scalar optimisation conditional on that comparison.
* [35] Latent Seminar, [Using Euclidean tensor geometry for lower bounds](https://lowrank.github.io/latent-seminar/2026-Fall/on-using-Euclidean-tensor-geometry-for-lower-bounds), gives the rectangular exponent under fixed error and the moving internal vertices used in the proof. The exponent and geometric construction are prior work. Our block weights separate, so no folding of a diagonal Fourier band is needed.
* [36] Eckart and Young, [The approximation of one matrix by another of lower rank](https://doi.org/10.1007/BF02288367), justifies the single-cut truncation in Table 4. It supplies no lower bound on a sum with two different cuts.

The specific application combines the weighted pricing norm, the two-block count spectrum and the price-preserving swap. Proposition 1 uses elementary singular-value bounds and is included for its finite financial interpretation. We make no independent priority claim for that inequality or the exponent. The assumed results on spectral functionals have not been independently re-proved in this project.

## Cancellation budgets and priority

[37] Yan Ru Pei, [The cost of cancellation in tensor crossings](https://peabrane.github.io/files/pei-2026-crossing-cancellation.pdf), version 1, 18 December 2026, [Zenodo record](https://doi.org/10.5281/zenodo.25422934). We compared Sections 1–6 directly. Pei's sum-of-norms budget is between our root-sum-square budget and \(\sqrt2\) times that budget. His main result gives the exact flat construction used in Theorem 6. The light-entry test in Section 4 implies the lower estimate of Proposition 1. Theorem 2 treats typical spectra in the exponent limit. Section 6 also discusses the unrestricted case under the geometric inputs. These general exponents and the flat construction are prior work.

The application here uses the particular binomial spectrum, an exact simultaneous relabelling argument before diagonal scaling, and the resulting finite inequality (53) for unequal block sizes. It permits variation within the retained spectral rectangle without consuming a factor of the budget. The transfer uses the fact that projection preserves the norm of the exact reweighted sum. A general approximate sum need not have that property. We make no priority claim for this relabelling trick in other fields.

Pei's [Modular tensor crossings with intermediate observations](https://peabrane.github.io/files/papers/modular-tensor-crossings-with-intermediate-observations.html) concerns copies with precision constraints and varying cuts for intermediate indices. Our four count axes, two prescribed cuts, ordinary real sums and static payoff comparison use a different specification. This second comparison is abstract-level. No external referee has evaluated this project.

## Requiring exact terminal sums, 24 December 2026

The [shared-label comparison](https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L2205-L2213) controls a Frobenius cosine. The [shifted crossing theorem](https://github.com/openai/math/blob/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/build/curvature.tex#L17-L34) represents an exact retained rectangle. Neither statement controls the relative error of a rare call after truncation. The [cancellation result](https://peabrane.github.io/files/crossing-cancellation.html) concerns the resource used in representing the crossing.

For the present problem the extra constraint is a fixed linear map from four counts to two totals, equation (23). It is invariant when the last two equal-length blocks are exchanged. Applying this exchange only to the residual gives an exact terminal correction on the second cut, a computable loss and a way to preserve the cancellation budget. Theorem 5 uses the same table for price comparisons and monitoring. No new claim about the general crossing exponent is needed.

A targeted search for low-rank option pricing with terminal marginal constraints and for binomial count crossings with monitoring did not identify this specific combination. This limited follow-up is separate from the original price-search ledger. It cannot establish priority for the residual construction or for marginal-preserving tensor approximations in general.

## Midpoint revision and priority, 24 December 2026

The [review search log](review/v1.2.0/queries.csv) and [source comparisons](review/v1.2.0/literature.md) refer to the preceding paper. The new article distinguishes the original grid error, the loss in a monitored norm, and the error of a named early payoff. Equation numbers here refer to version 1.3.0.

* [25] [Sester](https://arxiv.org/abs/2307.09710) studies whether intermediate marginal restrictions improve bounds over martingale couplings. [26] [Ben Daniel](https://www.preprints.org/manuscript/202612.1115) studies the computational problem of robust exchange pricing under uncertain dependence. We fix the input law and allow signed outputs. These are separate questions. Comparison based on problem statements.
* [27] [van Damme, Sreedhar and Ganahl](https://arxiv.org/abs/2505.17033) use binomial trees and matrix product states. [28] [Kastoryano and Pancotti](https://arxiv.org/abs/2203.02804) apply tensors in Fourier valuation. The reports motivate a comparison with direct computation. Their abstracts provide no evidence that the particular two-cut restriction is required by practitioners.
* [29] [Guo and Qiu](https://arxiv.org/abs/2201.10397) protect prescribed moments during truncation. Their abstract establishes a precedent for conservative compression. Our fixed maps are the pushforward to both terminal totals and the contraction to the early count pair. The swap and the extra strip are specific to these maps.
* [30] [Diaconis and Griffiths](https://doi.org/10.1111/j.1467-842X.2012.00654.x) discuss the bivariate binomial Lancaster expansion and correlated Bernoulli sums. This directly motivates Lemma 1. [31] [Kindler, Kirshner and O’Donnell](https://doi.org/10.1007/s11856-018-1646-8) relate correlation sensitivity to spectral tails in Gaussian and Boolean models. The published article has three authors. These are conceptual precedents for using changes of correlation to study omitted modes.
* [37] [Pei, Section 6](https://peabrane.github.io/files/pei-2026-crossing-cancellation.pdf#page=7) was checked at equations (5) and (6). His (6) gives our (49) by solving for the log rank. The truncation to \(d_m(\lceil\mathcal G\rceil)\) makes his dimension assumption applicable in (5). The manuscript now gives this reduction in Appendix C.1 and credits both statements at Theorem 4.

The additional analytic claim concerns the premium left after terminal repair. Equation (32) gives nonnegative equal-volatility coefficients. The original local price theorem determines the limiting transform on the index scale \(-r\log\rho\). This supplies the explicit relative bias in (31) for a particular construction. Equation (34) controls the omitted cross terms for different multipliers. Equations (35)–(37) distinguish an interval of midpoint prices from an exact joint early marginal. The reviewed sources did not supply this combination. No claim of universal optimality for the strip length or novelty for the general geometric exponent is intended.
