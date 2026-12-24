# Mathematical audit and counterexample register

**Scope.** Internal rederivation and deterministic verification of the two price theorems in *Exchange Options near Perfect Correlation*. This record uses the paper's notation and equation numbers. It separates proofs, numerical diagnostics and assumptions vulnerable to counterexamples. No third-party review is claimed.

## 1. What survives the audit

| Statement | Verdict | Essential qualification |
|---|---|---|
| Local uniform price ratio, (9)–(10) | Supported | Compare on \(|k|\le Mw\), including the forward. The bound in (9) controls a price divided by \(w\). It need not control relative error at growing \(z\). |
| Fixed positive log strike, Theorem 2(ii) | Supported | Coupled signs, \(q\to0\), bounded positive individual volatilities and \(h^2=O(q)\). Neither \(g\) nor \(h^2/q\) needs a limit for the equivalence. |
| Boundary multiplier, (13) | Supported by two derivations | The stated numerical constant requires the limiting \(G,\beta\), or must be interpreted along convergent subsequences. |
| All moving strikes with \(k/w\to\infty\) | A cubic-only extension is false | Theorem 2(iv) supplies the corrected union of conditions. |
| Same cubic rule for every covariance-matched tree | False | The rotation in Proposition 3 has the opposite fourth cumulant. |
| Fourth-order approximation across the entire divergent region | False | Use the finite-\(r\) rate (45) or the rare-event construction in Appendix A.4. |

## 2. Checks from the probability law

1. **Normalisation and signs.** Each conditional sign of either asset is fair before tilting, even if \(B\) is fixed. Thus \(\mathbb E[X_i\mid B_1,\ldots,B_n]=1\). Under \(\mathbb P_2\), the second sign has mean \(\tanh a_2\), and the spread is \(h\zeta\) on agreement and \(-g\zeta\) otherwise. Under \(\mathbb P_1\) the first sign has mean \(\tanh a_1\) and both coefficients of the first sign are positive when \(h>0\). This checks the opposite jump bias in the two measures. The binomial type law survives both changes.
2. **Exact drift constraint.** In (7), \(K_n(0)=K_n(1)=0\), including the rare branch because \(a_2-g/\sqrt n=-a_1\). Differentiation under the finite sum gives \(K_n''(t)=\operatorname{Var}_t(Y)\). Integrating over \([0,1]\) bounds the drift by \(Cw^2\). This controls the price linearisation uniformly even for \(w\ll n^{-1}\).
3. **Variance and skewness.** Write \(m=ph-qg\). The first three raw moments of \(Y\) are \(\tau m,\ w^2,\ \tau(ph^3-qg^3)\). Consequently
   \[
   K_n'''(0)=\frac{\tau(ph^3-qg^3)-3\tau m w^2+2\tau^3m^3}{\sqrt n}.
   \]
   It is generally nonzero. In the balanced regime it is \(O(q/n)\). Setting it to zero by symmetry under the numeraire would be incorrect.
4. **Local independence.** In the common sum the signs are filled even on disagreement cells with independent auxiliary signs. The fill-in cost is \(O(\sqrt q)\). Coupling each rare count with a Poisson variable and sharing signs yields a total difference with variance bounded by \(nq^2\) before scaling. Centring the signed discrepancy is what permits the bound even when \(nq^2\) grows. A total variation bound alone would lose the uniformity.
5. **Endpoint \(\nu\to0\).** The jump component can keep variance \(\eta\) at each finite row while its first absolute moment tends to zero. A proof based on convergence of second moments at this endpoint fails. The actual proof uses the absolute first moment and uniform integrability of linear payoffs.
6. **Converse.** If \(\eta/(1+\nu)\) fails to vanish, select \(\eta\to e>0,\nu\to\mu<\infty\). This forces \(w\to0\). For \(\mu>0\) the non-Gaussian law has variance one and a strictly smaller first absolute moment. The variance loss proves the endpoint \(\mu=0\) separately. Every interval in (10) contains zero, even \(M=0\).

## 3. Independent checks of Theorem 2

### The small-tilt calculation

Use \(T=k/q\), \(t_0=k/w^2+1/2\), \(r=\sqrt n/T\), \(B_*=k^2/q\). Under balance \(T\sqrt q\to\infty\). If \(r\to\infty\) then \(nq=B_*r^2\to\infty\). The derivative method gives
\[
\Delta(t_0)=\frac{qg^4t_0^4}{24n}(1+o(1)),\qquad
\Delta=K_n-K_{\rm G}.
\]
The lower orders divided by \(qt_0^4/n\) vanish because \(\Delta^{(j)}(0)=O(q/n)\) for \(j=1,2,3\) and \(t_0\to\infty\). The limiting coefficient follows directly from
\[
 \frac{qg^4}{24n}\left(\frac{k}{qA_n}\right)^4=
 \frac{g^4}{24A_n^4}\frac{k^4}{nq^3}.
\]
Keep \(A_n\) until after subtracting the two leading exponents. Replacing \(A_n\) by \(A\) in only one leading exponent could create an uncontrolled error of order \(B_*|A_n-A|\).

| Quantity | Bound | What it preserves |
|---|---|---|
| \(\Delta'(t_0)\) | \(O(k/r^2)\) | Saddle displacement \(O(T/r^2)\) by curvature of order \(q\). |
| Displacement cost | \(O(qT^2/r^4)=O(\Lambda/r^2)\) | Negligible compared with \(\Lambda\), including when \(\Lambda\to\infty\). |
| Tilted distribution error | \(O((nq)^{-1/2})\) | Distribution-function control applies to lattice laws. |
| Probability scale of a paying interval | \(1/(ts)\) | The relative error is controlled by \(ts/\sqrt{nq}=O(1/r)\). |
| Leading price factor | \(\varphi(0)/(st^2)\) | A positive overshoot contributes one more inverse power of \(t\) than a digital. |

The final additive \(o(1)\) in (43) is indispensable. For instance, the 256-step case on the first path in Table 1 has a negative log ratio despite the positive quartic term. A claim that the log ratio is equivalent to the quartic term even when that term vanishes is unsupported by the displayed error estimates.

### The transform route

Appendix A.6 expands the cosines directly and invokes a precise-deviation theorem for the Gaussian reference law. It does not use the tree saddle of Appendix A.3. Use \(y=z+w/2\), including the forward drift. A sequence argument gives uniformity for excesses between zero and \(6\log y+1\). A strict versus weak inequality is handled by a positive shift tending to zero after the limit. Beyond the cutoff, the normalised integrand is bounded by \(Cy e^{-u/2}\), whose integral is \(O(y^{-2})\). Pointwise digital convergence alone would leave a gap here.

### Completeness of the converse

* When \(r\to R>0\) is finite, \(\Psi_R(u)>Au^2/2\) for every \(u>0\). Evaluate this strict inequality at the positive maximiser of \(u-\Psi_R(u)\) to prove the strict rate difference. Pointwise inequality followed by an arbitrary supremum would be insufficient without an attained positive maximiser.
* When \(r\to0\) and \(\liminf k\sqrt n>0\), the ceiling in \(m=\lceil4k\sqrt n/G\rceil\) changes the event size by at most a constant factor. Then \(m/B_*=O(r)\) and the cost of all required positive jumps is \(o(B_*)\). The price bounds must be divided by \(k\) before taking logarithms.
* When \(k\sqrt n\to0\), that ceiling argument fails. Splitting by the count gives \(C_n=(g\sqrt n q/2)(1+o(1))+o(C_{\rm G})\). The no-jump term has strictly worse rate than the comparator, but is not assumed smaller than the one-jump term. At this scale \(C_{\rm G}\sim w\varphi(z)/z^2\). Squaring the ratio of the leading one-jump contribution and the comparator gives \((\pi\eta\nu/2)z^4 e^{z^2}\), fixing the sign and the factor four in \(D\).
* Any subsequence has a further subsequence on which \(k\sqrt n\) has an extended limit. If it is positive, take an extended limit of \(r\) as needed. If it is zero, use the count split. This proves both implications in (14) for sequences that alternate between the two routes.

## 4. Counterexamples to stronger readings

| Tempting inference | Construction | Decisive check |
|---|---|---|
| A correct positive local strike certifies the curve | \(q=1/(2n),h=0\) | At \(z=0\) the limiting ratio is 0.710272. At 0.5 it is 0.983922 and at 0.6 it is 1.048587. Continuity proves a matched strike. The general existence argument is Corollary 1. |
| \(nq\to\infty\) suffices for a fixed positive strike | \(q=n^{-1/2},h=g\sqrt q\) | \(nq\to\infty\) while \(nq^3\to0\). The finite-\(r\) proof gives a strictly positive log-rate gap. |
| A finite nonzero limit of \(nq^3\) is adequate | \(k=g=0.4,h=0,q=(8n)^{-1/3}\) | \(\mathcal R_n\to e^{1/3}\). At 262,144 steps the ratio is 1.37626 when the strike is on the grid. |
| Every moving distant strike obeys the cubic test | \(h=0,q=n^{-2}\), equation (47) with \(a=1\) | \(\Lambda\to\infty\) and \(\mathcal R_n\to1\). Varying \(a>0\) selects any positive limit. |
| The same necessity holds for every vanishing \(w\) | \(g=1,h=n^{-1/8},q=1/n\) | \(w\to0\) but \(h^2/q\to\infty\). Proposition 2 gives convergence at fixed \(k>0\) despite \(nq^3\to0\). |
| Exact matching of covariance preserves the rule | \(q=n^{-2/5},h=0\), different branch factors | Same log covariance and forward means. One ratio diverges, the other tends to one. The finite jump support and every marginal distribution are not held fixed. |
| The cubic criterion also applies to an in-the-money price | Any balanced \(q\to0\), fixed \(k<0\) | The intrinsic limit \(1-e^k>0\) forces relative accuracy. Apply the right-tail result to reversed time value only. |
| An observed large ratio indicates a large currency loss | ECB 2015, \(n=256,k=0.01\) | The ratio is about 11,550 and the absolute gap is about 0.5634 basis points of discounted first forward. |

## 5. Computation independent of the pricing algorithms

[The transform check](code/audit.py) starts with the four original branches and constructs \(\mathbb P_2\) by multiplying the branch probabilities by the second asset's normalised step. It never calls the pricing code. It computes centred moments of these reweighted branches directly, solves \(K_n'(t)=k\) and checks the movement cost \(K_n(t_0)-kt_0-[K_n(t)-kt]\) is nonnegative to rounding precision.

For \(q=j^{-2},n=j^6/64,k=g=0.4,h=\alpha g/j\), the limiting exponent difference is \(64/[24(1+\alpha^2)^4]\). At \(j=4096\) the direct results are as follows. Only four branches per evaluation are needed. The associated huge \(n\) is a transform parameter and no such tree has been enumerated.

| \(\alpha\) | Computed difference | Target | \(ts\) times the Berry–Esseen moment term |
|--:|--:|--:|--:|
| −1 | 0.16666655608 | 1/6 | 0.00048840 |
| 0 | 2.66666313808 | 8/3 | 0.00195312 |
| +1 | 0.16666655605 | 1/6 | 0.00048840 |

The [33-row output](results/saddle_audit.csv) retains row counts, normalisation residuals, the fourth cumulant, both saddles through their ratio, variance diagnostics and the movement cost. The [price checks](results/checks.json) use separate code. Numerical diagnostics can detect signs, constants and indexing mistakes. The limiting statements rely on the proofs.

## 6. Remaining limits of the work

The assumptions concern a particular martingale discretisation, deterministic forward normalisation and European exercise. The rotation changes more than the signs' dependence, while preserving the first forward moments and the log covariance. The unbalanced expansion does not classify cancellation at all higher orders. The coupling has an unspecified constant. There is no certified finite step count or interval bound on all rounding error. The source review and the independent derivations were conducted within this project and are not external peer review.

## 7. The two-date law and its two permitted cuts

| Possible failure | Check and conclusion |
|---|---|
| Inferring a price bound from a law bound | The supremum in (15) uses a unit ball defined by the product of fair marginals. It bounds absolute errors. Dividing by a rare option's price can destroy the guarantee. |
| Conflating tensor formats | The four coordinates are two blocks per asset. The starting-node transition kernel of the exploratory note is a different object. The omitted cut has rank one. |
| Mistaking one matrix rank for an obstruction to a sum on two cuts | The one-cut singular values give an upper bound on the required common width. The lower bound in Theorem 4 uses the external correlation theorem. Proposition 1 gives a finite lower bound with an explicit cancellation cap. |
| Conditioning on the wrong event in the odd case | Fix the first asset's last up indicator. This makes the shift on the second factor deterministic, and the remaining one-dimensional random shift belongs entirely to the first factor. The necessity proof only covers the second cut used alone. |
| Noncausal swap | With two steps and equal volatilities the first-date call changes from \(q\tanh(v_1/\sqrt 2)\) to \(\tfrac12\tanh(v_1/\sqrt 2)\). The swap preserves terminal sums but may reveal future increments. It is a static expectation rule. |
| Losing the error budget in truncation | The lower-bound rectangle keeps at least \((1+\delta)\mathcal E/2\) of squared energy. Its positive overlap is carried to unweighted labels by contractions on two individual axes. No small weight is inverted. The upper rectangle uses its own cutoff at discarded fraction \(\delta^2\). |
| Exact or changing tolerance | Theorem 4 needs a fixed \(0<\delta<1\). For zero error and positive correlation, every weight is nonzero and invertible on a finite grid. The effective cutoff argument then no longer applies. |
| Irregular block lengths | The proof extracts subsequences of normalised log dimensions. A zero limiting coordinate is covered by the direct one-cut product rank. |
| Logarithmic ambiguity | At \(q=n^{-1/3}(\log n)^d\) the exponent cannot distinguish convergence from divergence. Theorem 5 uses the actual geometric sum. |
| Overclaiming verification | The [Lean audit](formal/README.md) identifies which hypotheses encode external results and which inequalities the kernel checks. No finite experiment supplies a proof of a limiting exponent. |

The independent count recursion in [code/atg.py](code/atg.py) checks all terminal pairs as integers on 55 grids and tests 440 exchange payoffs. It also checks the three covariance formulas, a direct SVD against the spectrum, the two geometric residuals and the finite width inequality on signed truncated examples. The 144 annual grid rows use each calibration only once per step count. The [48 half-date tests](results/atg_monitor.csv) explicitly sum over the early joint law and the product of marginals. The relative law error, the half-date expectation ratio and the tree-to-Gaussian ratio have different denominators.

## 8. Checks for the growing budget and the sequence tests

* Pei's flat result gives a sum-of-norms cap. It implies the required root-sum-square cap in the correct direction. The transfer uses the exact flat equality at the padding stage, before discarding any output labels. If the target is only approximate there, restricting the sum could inflate the budget.
* Each cyclic shift acts on both copies of a label, independently for the two alphabets. The source first sums the squared branch norms over all output coordinates, checks the mean identity, and only then projects. A zero shift can violate the desired ratio. The [shift tests](results/weighted_shifts.csv) give explicit counterexamples to relying on that particular shift.
* In (51), the reciprocal scale is used only after proving \(4s_n<n\). In that range the geometric bounds imply \(8q_ns_n>1\). The proof does not replace a capped geometric sum by its infinite sum near the boundary.
* The moving-strike reduction is conditional on four analytic inputs. The lower and upper log-width arguments are conditional on the stated comparison and construction bounds. The [proof guide](formal/README.md) distinguishes these inputs from the finite checks, the unconditional sequence comparison and the exact first-date moment bound.

## 9. Can the same representation pass both tests?

Equation (3) uses a common Gaussian denominator for both price comparisons. If their maximum is small then the tree itself must price accurately by (4). Comparing only with the Gaussian would allow a deliberately biased table, and the converse would no longer follow. We never infer relative premium accuracy from a fixed two-date loss.

* A full swap is a counterexample to any unconditional European rank lower bound. The two-date restriction is necessary for the lower bound in Theorem 5. It is already present in Theorem 4.
* For a square of retained modes, swap the **difference** of the full and retained products. This is a difference of two rank-one terms on the second cut. Multiplication by the square root of the reference mass commutes with swapping only for identical blocks. The odd case first applies the even construction, then merges one extra sign pair.
* The correction is orthogonal to the retained rectangle on the first two spectral axes. The omitted diagonal terms are fixed by the swap and contribute zero to the error. All other omitted terms contribute twice their squared weights. Thus the loss is bounded by the square root of two times the original loss. Using the same cutoff as for uncorrected truncation need not meet the tolerance.
* The odd extension maps two late axes by the same degree shift. There are two common shifts. Each term preserves the rank caps separately and the sum can double them. Contraction uses binomial convolution after tensoring by the last sign pair. A norm upper bound alone would not preserve the unit cancellation budget. For that case the explicit pair has nonnegative inner product after the merge in spectral coordinates.
* This last property does not imply nonnegativity in count coordinates. For four steps, \(q=1/4,\ d=2\), the corrected mass at \((0,1,2,1)\) is \(-7/1024\). No claim of stepwise martingale consistency follows.

The [dense tests](results/repair_small.csv) exercise every cutoff for 270 combinations. The [annual calculations](results/repair_fx.csv) choose a 25% two-date tolerance and compute 192 terminal comparisons at 256 steps. Signed truncation gives eight negative calls. The 2015 ECB USD/HKD case at log strike 0.01 is also summed directly without a Fourier transform. The aggregate tests cannot distinguish two tensors with the same terminal sums. That is why the dense checks use the full four-axis representation.

## 10. Price sensitivity at the first fixing

The [original internal report](review/v1.2.0/README.md) and [calculation](review/v1.2.0/midpoint.md) remain tied to the reviewed commit. Sections 8 and 11 and Appendix D.6 of version 1.3.0 incorporate the midpoint test and add an unequal-volatility bound that uses both threshold vectors.

| Potential gap | Check and scope |
|---|---|
| Exact terminal restoration also restores the earlier price | The late degrees in a swapped entry are \(s,r\). Both must be zero to survive, and that entry belongs to the retained square. The entire swapped residual vanishes under early marginalisation. |
| Sign of the omitted terms | With equal multipliers and zero log strike, the coefficient of the minimum is a square. The call has the opposite sign on nonzero modes. Its omitted tail therefore gives overpricing. For four steps and \(d=2\), choosing \(k=2v/\sqrt n\) instead gives a product of opposite signs on the overlap, hence a strictly negative error. |
| Exchanging a limit with a moving cutoff | Transform convergence is pointwise, including the constant moment. Polynomial approximation on the compactified interval gives weak convergence. The limit has no mass at the compactifying endpoint or either bracketing threshold. For necessity at small cutoffs a fixed positive tail suffices. |
| Applying the ATM sign at unequal volatilities | Integrating the product of the two threshold columns gives the signed coefficient. Cauchy over degree and level introduces \(e^{k/2}\) by change of variable. The second moment bound is evaluated only under the uncompressed positive law. The denominator in (36) is Gaussian, using effective midpoint volatility. |
| Loss or cancellation hidden by the strip | The strip has first-two-axis support disjoint from the square and the new residual. Each component of the original factorisation is extended by zero. The extra energy is the same in the denominator and numerator of the squared cancellation ratio. After an odd step the sign proof applies to the explicit construction. |
| A marginal exactness claim mistaken for a joint law | After summing over the late indices each separated product has early rank at most one. Full early accuracy forces \(2R\ge a+1\). The digital benchmark still sees two-period error even when the early and terminal distributions are exact. |

The [dense tests](results/strip_small.csv) use every cutoff pair on 498 small instances. There are [15 equal-volatility path calculations](results/midpoint_path.csv), [200 unequal-volatility tests](results/midpoint_unequal.csv) and [240 historical-input comparisons](results/midpoint_fx.csv). The [six implementations](code/query_cost.py) are checked against direct four-dimensional cumulative sums on all 1,296 digital queries. Logical float64 payloads allow identical arrays to be shared. They exclude working memory. Timings are a single local measurement, and are excluded from numerical pass criteria.

The [Lean crosswalk](formal/README.md) states the hypotheses for each finite reduction. The analytic limits and geometric inputs are outside Lean. Neither the tests nor the lower bound imply that the specific sufficient cutoff is optimal.
