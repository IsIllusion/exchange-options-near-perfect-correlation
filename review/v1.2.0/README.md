# Technical referee report on Exchange Options near Perfect Correlation

**Recommendation — major revision before submission.**

24 December 2026 · [Reviewed manuscript, v1.2.0](https://github.com/IsIllusion/exchange-options-near-perfect-correlation/blob/204a3ac1ace4b448e1fb57871861ca9f44a0e977/output/pdf/Exchange_Options_near_Perfect_Correlation.pdf) · [Source at the reviewed commit](https://github.com/IsIllusion/exchange-options-near-perfect-correlation/blob/204a3ac1ace4b448e1fb57871861ca9f44a0e977/paper.tex)

[中文审稿摘要](summary-zh.md) · [Counterexample and proposed remedy](midpoint.md) · [Priority assessment](literature.md) · [Search log](queries.csv)

This is an AI-assisted internal review requested by the author. It includes independent derivations and fresh code paths. It is not an external peer review or an editorial decision. The version under review is unchanged. All theorem and equation numbers below refer to that version.

## 1. Editorial assessment

I find no fatal error in Lemma 2 or Theorem 5 as stated for **signed static arrays, the two prescribed cuts, a fixed weighted tolerance, and midpoint splits**. The geometric conclusions rely on the external crossing theorems. The proof of the price criteria also survives the checks below. Two questions would drive my recommendation to an editor.

1. **What does a monitored client actually receive?** The paper prices every terminal claim exactly relative to the original tree. For the midpoint claim it controls a norm of the entire law. These are different service levels. In fact the paper's own construction leaves a strictly positive limiting relative bias on its own midpoint ATM exchange option at every fixed tolerance. The example below identifies the missing financial implication.
2. **Which part of the lower bound belongs to this paper?** The flat cosine inequality (40) is algebraically identical to Pei (6). Theorem 4's leading exponent follows from Pei (5) after a logarithmic-scale truncation. The distinctive additional restriction is exact terminal aggregation at the monitored width. This needs to be stated where the geometric estimate first appears.

The most attractive results are the call-level converse in Theorem 2, especially beyond the quartic expansion, and the selective swap in Lemma 2. I would keep them in one paper if Section 7 also addressed a specific monitored contract. The [supplementary analysis](midpoint.md) gives one way to do that.

## 2. Independent check of Lemma 2, page 9

Let $P=P_a$ and let $H$ denote the low-degree block in raw count masses. Use tensor indices $(i,j,u,v)$ in the order of the paper. Before weighting, the corrected array is

$$
\widehat L_{ijuv}=H(i,u)H(j,v)+P(i,v)P(j,u)-H(i,v)H(j,u).
$$

**Aggregation and rank.** For fixed $i,j$ and fixed $u+v$ the last product sums to the same quantity as the first. The remaining product yields the original terminal law after the same relabelling. This verifies all terminal payoffs at once. The last two terms together have rank at most two on $iv\mid uj$. This is the cost of the correction, not the total width. Equal block sizes make the swap both admissible and isometric in the whitened arrays. For unequal blocks this argument cannot be used as written.

**Error and budget.** In the common orthonormal basis, the row $(r,s)$ of the original matching tensor has a single column $(r,s)$. Outside the retained square the correction puts that same weight in column $(s,r)$. When $r=s$ the discrepancy is zero. Otherwise the two positions contribute $2\rho^{2(r+s)}$. Different rows cannot interfere. This proves (25) with its diagonal exclusion. It is important to choose the two low-rank summands on the retained coordinates *before* extending them by zero. With this support condition the added residual is orthogonal to both summands, so adding its energy to both numerator and denominator keeps the squared budget below the larger of its old value and one. Orthogonality to the sum alone would not justify this step. The text supplies the required condition.

**Boundary check.** At $a=d=2,\rho=1/2$ the mass at $(0,1,2,1)$ is exactly $-7/1024$. The formula is consistent with the definition of the signed class. The construction would fail a nonnegative-probability requirement. The explicit decomposition may be evaluated as a signed pricing functional, but it does not justify conditional prices for hedging or exercise.

## 3. Independent check of Theorem 5, pages 10–11

| Step | Finding |
|---|---|
| Lower bound | Dropping the terminal constraints enlarges the feasible set. Theorem 4 and Proposition 1 apply to the remaining monitored problem. Exact aggregation contributes no lower bound in this argument. |
| Even-step upper bound | Each dropped block tail has energy fraction at most $e^{-c}$. The union loses at most $2e^{-c}$, and (25) at most doubles that loss. The choice $c=\log(4/\delta^2)$ is sufficient. A cutoff chosen only for ordinary truncation need not work. |
| Bounded cancellation | Taking the full retained square on the first cut gives ranks at most $d^2$ and two, with $\kappa=1$. The asymptotic lower order follows from (22). This argument does not bound the numerical conditioning of the internal factors. |
| Odd-step extension | Verified separately below. A tolerance of $\delta/\sqrt2$ on the even part is sufficient. The two common degree shifts double the rank caps at most. |
| Joint accuracy | At any strike the triangle inequality gives $e_n\le2J_n$ after taking suprema. An exact terminal rule gives equality $J_n=e_n$. The chosen joint comparison is essential for necessity. Accuracy against the Gaussian alone would not imply accuracy of the original tree. |
| Conversion of scales | $s_n\asymp\min(n,1/q)$ and either grid criterion implies $nq\to\infty$. Thus $4qs_n\to1$. The boundary multiplier in (28) uses $k^4/(nq^3)\sim64k^4s_n^3/n$ when $nq\to\infty$. The coefficient $8/3$ follows from $64/24$. For a divergent spectral ratio the geometric upper bound suffices. |

**Odd-step calculation.** In scaled coordinates let $J_e$ send an old late degree $s$ to $s+e$ with coefficient $\sqrt{\binom as/\binom{a+1}{s+e}}$. Group subsets in the symmetric sign sum according to whether the extra site belongs to the subset. The last paired signs have only degree pairs $(0,0)$ and $(1,1)$, with weights $1,\rho$. Thus the extension on the ordered four axes is

$$
I\otimes J_0\otimes I\otimes J_0+
\rho I\otimes J_1\otimes I\otimes J_1.
$$

Each term acts by separate maps on every cut. The norm bound follows by appending the pair at cost $\sqrt{1+\rho^2}$ and applying the two binomial merge matrices. The merge rows are orthonormal by convolution. The target norm is nondecreasing. In the explicit bounded pair both arrays have nonnegative spectral coefficients, as do the two extension maps. Their inner product therefore stays nonnegative, which is enough for $\kappa\le1$. A generic contraction would not imply that budget conclusion. The argument covers midpoint splits, not arbitrary imbalanced monitoring dates.

**Small editorial corrections.** Define the contraction $Z\mapsto\widehat C_Z$ at its first use or point directly to (17). Distinguish the budget $K$ from the exchange ratio and the four-index mass $L$ from the log spread. State explicitly that the finite upper bound controls a common flattening rank. It gives neither a storage bound nor a runtime improvement. The unrestricted existence argument is not implemented by the square truncation in Table 5.

## 4. The main financial objection

For equal halves the dual norm bound permits absolute errors as large as $\delta s_n\|f\|_{L^2(\omega)}$. On a price-accurate balanced path $s_n\sim1/(4q)$. Even for an early ATM call with a bounded independent-reference norm, this general bound becomes uninformative as $q$ decreases. The paper acknowledges that distinction. The missing step is to test its **actual construction**, not just the inequality.

For the half-date exchange call in Section 6.3, the swapped residual integrates to zero when the late variables are summed out. Its price is exactly the price of the truncated early block. With equal constant total volatilities and the cutoff in the proof of Theorem 5, the relative bias against the original early call tends to

$$
\frac{1}{2\sqrt{\pi}}\int_{\log(2/\delta)}^\infty e^{-y}y^{-3/2}\,dy>0.
$$

At $\delta=0.25$ this is about **0.749%**. At $n=1{,}048{,}576$, $q=n^{-1/4}$ and $v=0.2$, the independent computation gives **0.611%**. Along this path both terminal grid criteria hold. The proof is a positive spectral-tail calculation in [the midpoint note](midpoint.md). This refutes a stronger interpretation about relative accuracy of the earlier call. It does not refute the theorem, which promises relative accuracy for the terminal option.

**Recommendation.** Preserve an additional strip of modes with second degree zero. Taking it to width $O(q^{-1}\log(1/q))$ restores local midpoint relative accuracy without changing the leading rank exponent. Requiring the entire first-date joint law is a materially stronger demand. Its observed matrix has rank $a+1$ and every two-cut representation contracts to rank at most $2R$. Thus $R\ge(a+1)/2$. A complete strip gives an upper construction. On fixed-positive-strike accurate grids the resulting order is $n$ even without a cancellation cap. This comparison would explain the economic choice of information to retain.

One further modelling issue remains. The ordinary early-versus-late cut already factors exactly at rank one. Explain a realistic downstream calculation or storage interface in which only the two selected cuts are available. Without that constraint the question still has mathematical value as a representation problem but says little about optimal computational cost in finance.

## 5. Checks on the rest of the paper

| Claim | Referee check and residual risk |
|---|---|
| Model, equations (1)–(8) | The normalised asset multipliers have conditional mean one under either branch type. Under the second numeraire the sign is tilted and the type probability remains $q$. In (7), $a_2+h/\sqrt n=a_1$ and $a_2-g/\sqrt n=-a_1$ at $t=1$. The two endpoints of the cumulant generating function agree with the martingale condition. |
| Theorem 1 | Filling the missing common signs costs $O(\sqrt q)$ in standardised mean absolute distance. The Bernoulli–Poisson discrepancy per cell is $2(q-1+e^{-q})\le q^2$. Sharing fair signs gives a variance bound, avoiding a false restriction on $nq^2$. The strict absolute-moment comparison handles finite intensity and the positive share. The zero-intensity case loses variance. A single positive strike cannot replace the local window. |
| Theorem 2, regular tail | In the notation of Section 5 the fourth derivative is $(q/n)(g^4+o(1))$ on the tilt range when $r\to\infty$. The saddle displacement costs $O(\Lambda/r^2)$. The Berry–Esseen error multiplied by $ts$ is $O(1/r)$, sufficiently small for the payoff interval. The additive $o(1)$ in (34) must be retained when $\Lambda\to0$. |
| Theorem 2, converse | For finite positive $r$, $\Psi_R(u)>Au^2/2$ at the positive maximiser, so the rate gap is strict. At $r\to0$ the condition $\liminf k\sqrt n>0$ suffices for the event's log cost to be $o(k^2/q)$. That estimate need not hold when $k\sqrt n\to0$, which the proof correctly treats separately. The one-jump contribution divided by the comparator is asymptotic to $\sqrt{\pi\eta\nu/2}\,z^2e^{z^2/2}$. The no-jump term needs its separate additive remainder. The subsequence argument covers oscillation. |
| Appendix A.6 and B | The independent transform argument uses a non-lattice Gaussian reference law and only a finite limiting transform residue. The moving payoff is controlled by a logarithmic overshoot cutoff. The unequal-volatility expansion is additive at fourth-moment cancellation. For the rotated signs the fourth cumulant is asymptotic to $-2w^4/n$, explaining the opposite sign. No general comparison of all covariance-matched trees follows. |
| Lemma 1 and Theorem 3 | The orthogonal count basis follows by matching subsets. The odd second-cut rank obstruction uses irreducibility of the bilinear branch polynomial, with determinant $\rho/4$ for $\rho>0$. This does not prove necessity for a sum on both cuts. |
| Theorem 4 and Proposition 1 | The rectangle overlap is at least $(1-\delta)\mathcal E/2$ for the stated lower-bound cutoff. Weight multiplication is a contraction on individual axes. Matrix spectral norm one on both cuts yields (22) by Cauchy–Schwarz on the singular modes. The geometric inputs are external. See the [direct comparison with Pei](literature.md). |
| Lemma 5 and Theorem 6 | Simultaneous shifts preserve the flat target. Averaging the squared branch norms before removing padded labels is valid because the sum is exact there. Reversing that order for a general approximate sum could change the ratio. Pei's sum-of-norms budget implies the required root-sum-square bound in the right direction. |
| Formal evidence | The relevant Lean results check the finite sum, permutation loss, budget inequality and pointwise price comparison. The residual support calculation, rank factors, odd merge, exact crossing construction and full probability limit proofs remain outside that certification. The number of Lean declarations does not measure the fraction of a theorem formalised. |

## 6. Data, replication and publication value

The [FX audit](fx_audit.py) starts from both archived daily files and reconstructs the three sets of 16 annual covariances. Conditional on the first up count $i$, the second up count is $i-\operatorname{Bin}(i,q)+\operatorname{Bin}(n-i,q)$ with independent changes. The audit uses direct count convolutions, a numerical eigendecomposition of the weighted block and ordinary polynomial multiplication. It imports none of the paper's routines. It reproduces every cutoff, the 192 prices at 256 steps and the 48 earlier fixings within $2\times10^{-15}$ absolute price difference in the review run. It confirms all eight negative truncated calls. The ECB USD/HKD median tree and truncated ratios at $k=0.01$ are 1.6187 and 0.9569. Neither is an observed option premium.

Table 4's 4,040 median lower bound uses the **unit cancellation budget**. The unrestricted geometric remainder can be vacuous here. As a scale illustration, put $d_1=d_2=129$, $s=90.186$, $\delta=.10$ in the first inequality of (41). The resulting guaranteed cosine is about 0.286. Substitution in (40) gives $\log_2R\ge-3.61$, weaker than $R\ge1$. This calculation uses a representative median scale, not a bound on the median optimal rank. Table 5's explicit ECB USD/HKD median width is 16,002.5 out of 16,641 on the first cut. The experiment demonstrates fidelity and sensitivity, not a practical compression gain.

**Publication assessment.** The paper offers a credible specialist contribution in computational mathematical finance. The near-singular, call-level converse is stronger than the cubic heuristic. The price-preserving correction is concise and useful once its information constraint is explicit. The broader geometry has close antecedents. An empirical finance claim would need option quotes or an independent economic identification strategy. Historical covariance suffices for the current numerical illustration.

For a computational submission such as the [Journal of Computational Finance](https://www.risk.net/journal-of-computational-finance), compare absolute premium error, storage and time with direct terminal and monitored recursions. For a more theoretical submission such as [SIAM Journal on Financial Mathematics](https://www.siam.org/publications/siam-journals/siam-journal-on-financial-mathematics/), the stronger case would be the call-level classification together with the distinction between approximate local midpoint prices and exact early marginals. These are scope judgments, not predictions of acceptance.

**Revision order.** First state exactly what the two-date guarantee buys and add a test of the midpoint contract. Next credit the finite and asymptotic crossing results at their point of use. Then motivate the cuts, report a direct baseline and separate formal checks from external inputs. If no financial reason for the cuts can be supplied, lead with the pricing classification and shorten the geometry to a clearly delimited application.

## Reproduction

Run from the repository root with Python 3.10 or later and NumPy. The review used NumPy 2.2.6. Leave Python assertions enabled.

~~~sh
python review/v1.2.0/check.py
python review/v1.2.0/fx_audit.py
~~~

The first command checks [224 exact rational cases](finite.csv), split equally between the submitted correction and the full-strip variant, plus 108 small quadrature comparisons and [12 asymptotic-path observations](midpoint.csv). The rank checks use rational elimination. The second command independently reconstructs the main 256-step FX comparisons. The checks are deterministic. No finite sample proves the asymptotic exponents.
