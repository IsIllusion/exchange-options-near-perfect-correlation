# A test of the actual midpoint exchange claim

[Review](README.md) · [Reviewed source, Sections 6–7](https://github.com/IsIllusion/exchange-options-near-perfect-correlation/blob/204a3ac1ace4b448e1fb57871861ca9f44a0e977/paper.tex#L252-L483) · [Numerical path](midpoint.csv) · [Independent check](check.py)

This note derives a consequence of the submitted construction, then proposes two modifications. These are analytical checks for the review. They are outside v1.2.0 and have not been checked in Lean. Neither the bias below nor the possible remedies establish an optimal price error among all low-rank representations.

## 1. What the correction leaves at the monitoring date

Take $n=2a$, equal total volatilities $v>0$, $q\downarrow0$ with $nq\to\infty$, and $\rho=1-2q$. Let $\mu_a$ be the fair binomial marginal and $K_r$ the orthonormal sign-product functions in Lemma 1. For the exchange fixed at the first date, put

$$
m_i=\exp\{(2i-a)v/\sqrt n-a\log\cosh(v/\sqrt n)\},\qquad f(i,u)=(m_i-m_u)^+.
$$

Write $A_a(q)$ for its original value and $\widehat A_{a,d}(q)$ for its value under the corrected array (24). When summing out the late counts in raw mass coordinates, the two late spectral indices must be zero. A retained entry $(r,s,r,s)$ contributes exactly when $s=0$. A swapped residual entry $(r,s,s,r)$ would need $s=r=0$, which is already retained. Therefore the corrected first-date law is exactly

$$
P_{a,d}(i,u)=\mu_a(i)\mu_a(u)\sum_{r=0}^{d-1}\rho^r K_r(i)K_r(u).
$$

It equals the first-date marginal of the uncorrected truncation. The terminal correction has no effect at all on this particular fixing. This is a consequence of the support, independent of how the retained rectangle is factorised.

## 2. A strictly positive relative error in the limit

**Claim.** Put $\lambda=-\log\rho$. If $\lambda d\to t\in(0,\infty)$, then

$$
\frac{\widehat A_{a,d}(q)-A_a(q)}{A_a(q)}
\longrightarrow
B(t)=\frac{1}{2\sqrt\pi}\int_t^\infty e^{-y}y^{-3/2}\,dy
=\frac{e^{-t}}{\sqrt{\pi t}}-\operatorname{erfc}(\sqrt t)>0.
$$

**Proof.** Under two independent draws $I,U$ from $\mu_a$, define, for $1\le r\le a$,

$$
b_{a,r}=-\mathbb E[f(I,U)K_r(I)K_r(U)]
=\int_0^\infty \Big(\mathbb E[K_r(I)\mathbf 1_{\{m_I>z\}}]\Big)^2\,dz\ge0.
$$

Indeed $f=m_I-\min(m_I,m_U)$, the first term vanishes after integrating against $K_r(U)$, and the minimum is the integral of a product of two threshold indicators. At $\rho=1$ the first-date counts coincide and the call costs zero. Hence its degree-zero coefficient is $\sum_{r\ge1} b_{a,r}$. For $s\ge0$ set

$$
F_a(s)=\sum_{r=1}^a b_{a,r}(1-e^{-sr}).
$$

The price is $A_a(q)=F_a(\lambda)$ and the overvaluation is $\sum_{r=d}^a b_{a,r}e^{-\lambda r}$. For fixed $u>0$, $F_a(u\lambda)$ is the same call at disagreement probability $q_u=(1-e^{-u\lambda})/2\sim uq$. Its total volatility per asset over this half is $v/\sqrt2$. Applying Theorem 1 with $a$ steps gives

$$
F_a(u\lambda)\sim v\sqrt{q_u/\pi},\qquad
F_a(u\lambda)/F_a(\lambda)\longrightarrow\sqrt u .
$$

At $u=0$ the ratio is zero. No uniform approximation in $u$ is needed. The same scaling follows directly by a triangular-array central limit theorem for the spread under the second numeraire. After division by its standard deviation the largest jump is $O((aq_u)^{-1/2})$, the drift vanishes and the second moments are bounded. Linearising the exponential costs $O(q_u)$ by the martingale identity.

Consider the probability measures on $[0,\infty)$

$$
\pi_a=\frac{\sum_{r=1}^a b_{a,r}(1-e^{-\lambda r})\,\delta_{\lambda r}}{F_a(\lambda)}.
$$

Their Laplace transforms converge for every $u\ge0$ to

$$
\frac{F_a((u+1)\lambda)-F_a(u\lambda)}{F_a(\lambda)}
\ \longrightarrow\ \sqrt{u+1}-\sqrt u
=\int_0^\infty e^{-uy}\frac{1-e^{-y}}{2\sqrt{\pi}y^{3/2}}\,dy .
$$

The integral follows by writing $(1-e^{-y})/y=\int_0^1 e^{-wy}\,dw$ and integrating in $y$. The limit at zero is one. The continuity theorem for Laplace transforms yields weak convergence to the displayed density. The relative bias is the integral of $\mathbf 1_{\{y\ge\lambda d\}}/(e^y-1)$ against $\pi_a$. For large $a$ its support stays above $t/2$. Bracket the moving cutoff by $t\pm\varepsilon$ and use absence of atoms there. Letting $\varepsilon\downarrow0$ gives the formula. Integration by parts yields its complementary-error-function form. This also proves the finite bound

$$
0\le \frac{\widehat A_{a,d}-A_a}{A_a}\le\frac{1}{e^{\lambda d}-1}.
$$

**Application to the proof of Theorem 5.** With $d=d_a(\log(4/\delta^2))$, the cap $a+1$ eventually does not bind because $aq\to\infty$. Since $\lambda/(1-\rho^2)\to1/2$, we get $t=\log(2/\delta)$. For $\delta=0.25$, $B(t)=0.0074892457$ to ten decimals. Thus both price tests in Theorem 5 can pass while the midpoint ATM premium of the very same construction retains about **0.749%** relative error. Take $q=n^{-1/4}$ so that even $nq^3\to\infty$. The absolute midpoint difference tends to zero. This is consistent with every assertion of Theorem 5.

This number uses the sufficient cutoff in the **proof**. Table 5 uses the smallest cutoff satisfying (25) at finite $n$, on annual unequal-volatility inputs. Those are different experiments. The 25% tolerance is a relative error for the full weighted array, not a premium tolerance.

## 3. A small change that also prices local midpoint calls

Return to the balanced case $h^2=O(q)$, allowing unequal volatilities. Keep the original square and additionally retain the entries

$$
d\le r<D,\quad s=0,\qquad
D=\min\!\left\{a+1,\max\!\left(d,
\left\lceil\frac{(1+\epsilon)\log(1/q)}{-\log\rho}\right\rceil\right)\right\},\quad\epsilon>0.
$$

Swap only the residual of this larger set. Each added mode costs one rank on the first cut. Together the added strip is a product of a paired early block and a degree-zero late block. Its swap costs at most one further rank on the second cut. The correction therefore has rank at most three there. Terminal aggregation is still exact. Formula (25) now sums over a smaller omitted set, since the first two spectral labels are unchanged by the swap. The strip, the old square, and the new swapped residual have disjoint first-two-axis support. Their orthogonality preserves the cancellation estimate, including the unit budget for the explicit pair.

The first-date marginal is now $P_{a,D}$. If $D=a+1$ it is exact. Otherwise its weighted Frobenius error is at most $\rho^D/\sqrt{1-\rho^2}$. Every exchange call is bounded above by the first normalised multiplier. That multiplier has bounded second moment under the independent marginal, uniformly for the allowed volatilities, since $(1+\tanh^2(v_1/\sqrt n))^a\le e^{v_1^2}$. On a fixed standardised window around the midpoint forward the Gaussian premium is bounded below by a positive constant times $\sqrt q$. Hence the compression error relative to that premium is uniformly

$$
O(\rho^D/q)=O(q^\epsilon).
$$

The midpoint tree itself passes the local comparison by Theorem 1 when $nq\to\infty$. The extra first-cut rank is $O(q^{-1}\log(1/q))=o(q^{-\sqrt2})$. The original exponents survive. For $n=2a+1$ append the last pair as in Theorem 5, with the even approximation run at $\delta/\sqrt2$. The original early counts are unchanged. The effective first-date volatilities become $v_i\sqrt{a/n}$. The same orders and the unit-budget conclusion follow.

This extension would connect the rank theorem to a named intermediate contract at no change of leading exponent. It does not guarantee relative errors for general path-dependent claims or fixed distant midpoint strikes.

## 4. A stronger requirement changes the rank

Instead require the **entire joint early-count marginal** in addition to the terminal totals. Contract the two late axes against their degree-zero vectors. On either cut this is left and right matrix multiplication, possibly after transposition. Thus the rank of the resulting early matrix is at most $2R$. The target has $a+1$ nonzero singular values for $0<\rho<1$. Consequently $R\ge(a+1)/2$.

The preceding strip with $D=a+1$ attains both marginals exactly with at most $a+1$ extra first-cut ranks and one further second-cut rank. Combining this with the original lower bounds gives, for fixed $\delta$, midpoint splits and $s_n=S_a(\rho^2)$,

$$
\log R_{\rm both}=\max\{\log n,\sqrt2\log s_n\}+o(\log n),
\qquad R_{{\rm both},K}=\Theta_{\delta,K}(\max\{n,s_n^2\})
$$

for fixed $K\ge1$. In particular $nq^3\to\infty$ forces both widths to have order $n$, since then $q^{-2}=o(n)$ and the simple bounded construction suffices. Requiring exact early and terminal marginals is much stronger than pricing a single earlier option. Neither requirement alone specifies a conditional martingale law.

## 5. Independent computation

[check.py](check.py) uses rational multinomial sums and elimination for the small grids. For the limiting path it uses a one-dimensional quadrature. Here is its derivation. Set $s=v/\sqrt{2a}$, $p(\theta)=(1-\cos\theta/\cosh s)/2$ and let brackets denote the uniform average on $[0,\pi]$. The generating polynomial of $\mu_a(i)K_r(i)$ is $2^{-a}\sqrt{\binom ar}(z-1)^r(1+z)^{a-r}$. For $r\ge1$, division by $z-1$ gives the polynomial of the upper sums over $i>j$, indexed by $j$. Weight their squares by $m_{j+1}-m_j$ and integrate the squared polynomial at $z=e^{s+i\theta}$ using orthogonality of cosines. This gives

$$
b_{a,r}=\frac{\tanh s}{2}\binom ar\langle p^{r-1}(1-p)^{a-r}\rangle,\qquad
A_a(q)=\frac{\tanh s}{2}\left\langle\frac{1-(1-2qp)^a}{p}\right\rangle .
$$

The tail uses the binomial expansion of $(1-2qp)^a=(1-p+\rho p)^a$ with terms below $d$ removed, divided by $p$. Both integrands are polynomials of degree at most $a-1$ in $\cos\theta$. The midpoint angles $(j+1/2)\pi/m$ with $m=\lceil a/2\rceil$ integrate them exactly in exact arithmetic. The large-grid implementation is floating point. It checks 108 small prices and differences against direct finite sums before computing the 12 larger-grid comparisons.
