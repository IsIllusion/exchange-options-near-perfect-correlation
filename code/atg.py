"""Check two-block sign laws independently of the pricing routines.

All terminal probabilities in the small tests are compared as integers
with a common denominator. The transforms and model prices use float64.
"""
from pathlib import Path
from fractions import Fraction
from math import ceil, comb, cosh, exp, expm1, log, sqrt
import csv
import numpy as np

OUT = Path(__file__).resolve().parents[1] / "results"


def write(name, rows):
    with (OUT / (name + ".csv")).open("w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        wr.writeheader()
        wr.writerows(rows)


def counts(m, q):
    """Integer coefficients of the m-th power of the branch polynomial."""
    same, diff = q.denominator - q.numerator, q.numerator
    v = np.ones((1, 1), dtype=object)
    for _ in range(m):
        p = np.zeros((len(v) + 1,) * 2, dtype=object)
        p[:-1, :-1] += same * v
        p[1:, 1:] += same * v
        p[:-1, 1:] += diff * v
        p[1:, :-1] += diff * v
        v = p
    assert v.sum() == (2 * q.denominator) ** m
    return v


def marginal(m):
    return np.array([comb(m, j) / 2**m for j in range(m + 1)])


def spectrum_test(m, v, rho):
    """Transform the joint law by symmetric sign products, without SVD."""
    s = np.arange(m + 1)
    basis = np.array([[sum((-1)**(r-t) * comb(i, t) * comb(m-i, r-t)
                           for t in range(r+1)) / sqrt(comb(m, r))
                       for r in range(m+1)] for i in range(m+1)])
    mu = marginal(m)
    np.testing.assert_allclose(basis.T @ (mu[:, None]*basis), np.eye(m+1),
                               atol=2e-13, rtol=0)
    joint = v.astype(float) / float(v.sum())
    error = basis.T @ joint @ basis - np.diag(rho**s)
    assert abs(error).max() < 2e-13
    return abs(error).max()


def geom(m, x):
    if x == 1:
        return float(m+1)
    if x == 0:
        return 1.0
    return -expm1((m+1)*log(x)) / (1-x)


def totals(law, n):
    out = np.zeros((n+1, n+1), dtype=object)
    for i, j, k, l in np.ndindex(law.shape):
        out[i+j, k+l] += law[i, j, k, l]
    return out


def check_law(n, q):
    a, b = n//2, n-n//2
    rho = 1-2*float(q)
    x = rho**2
    pa, pb = counts(a, q), counts(b, q)
    terminal = counts(n, q)
    path = pa[:, None, :, None]*pb[None, :, None, :]
    swap = np.zeros_like(path)
    crossed = pa[:, None, None, :]*pa.T[None, :, :, None]
    # With an odd number of signs the last paired move stays in block two.
    residual = counts(b-a, q)
    for u, v in np.ndindex(residual.shape):
        swap[:, u:u+a+1, :, v:v+a+1] += residual[u, v]*crossed
    for law in (path, swap):
        np.testing.assert_array_equal(totals(law, n), terminal)
        assert law.min() >= 0
    for axes in [(0, 1), (2, 3)]:
        np.testing.assert_array_equal(path.sum(axis=axes), swap.sum(axis=axes))
    den = float(terminal.sum())
    f, g = path.astype(float)/den, swap.astype(float)/den
    diag_err = max(spectrum_test(m, v, rho)
                   for m, v in [(a, pa), (b, pb), (n, terminal)])
    mu = np.outer(marginal(a), marginal(b))
    ref = mu[:, :, None, None]*mu[None, None, :, :]
    i, j, k, l = np.indices(path.shape)
    mt = marginal(n)
    lifted = ref * (terminal.astype(float)/den/np.outer(mt, mt))[i+j, k+l]
    energy = geom(a, x)*geom(b, x)
    np.testing.assert_allclose((f*f/ref).sum(), energy, rtol=2e-13)
    np.testing.assert_allclose(((f-lifted)**2/ref).sum(),
                               energy-geom(n, x), atol=3e-12, rtol=0)
    rel = sqrt(((f-g)**2/ref).sum()/energy)
    if a == b:
        np.testing.assert_allclose(rel**2, 2-2*geom(a, x*x)/energy, atol=2e-13, rtol=0)
    moment = (i-a/2)*(k-a/2)
    np.testing.assert_allclose([(law*moment).sum() for law in (f, g, lifted)],
                               [a*rho/4, 0, a*a*rho/(4*n)], atol=2e-13, rtol=0)
    # Test the finite rank bound directly on mixed-cut approximations.
    # The combination of two differently truncated diagonals is signed
    # when its second term has a negative weight.
    for r1, r2, c1, c2 in [(1, 2, .75, .25), (2, 3, 1.5, -.75), (2, 2, 11., -10.)]:
        u = np.zeros((a+1, b+1))
        v = np.zeros_like(u)
        target = np.outer(rho**np.arange(a+1), rho**np.arange(b+1))
        order = np.argsort(-target.ravel(), kind="stable")
        u.flat[order[:r1]] = c1*target.ravel()[order[:r1]]
        v.flat[order[:r2]] = c2*target.ravel()[order[:r2]]
        s = np.sum((u+v)**2)
        budget_sq = (np.sum(u*u)+np.sum(v*v))/s
        recovered = energy-np.sum((target-u-v)**2)
        assert recovered <= 2*max(r1, r2)*budget_sq + 1e-12
    # Each support size is a rank bound on either cut.
    matrix = (f/np.sqrt(ref)).reshape(mu.size, mu.size)
    singular = np.linalg.svd(matrix, compute_uv=False)
    expected = np.sort(np.outer(rho**np.arange(a+1), rho**np.arange(b+1)).ravel())[::-1]
    np.testing.assert_allclose(singular, expected, atol=2e-13, rtol=0)
    second = g.transpose(0, 3, 2, 1).reshape(mu.size, mu.size)
    rank = np.linalg.matrix_rank(second, tol=1e-12)
    assert rank == (1 + int(a != b and rho != 0))
    max_gap = 0.
    for v1, v2 in [(0.2, 0.2), (0.21, 0.16)]:
        def forward(v, ups):
            return np.exp(v*(2*ups-n)/sqrt(n) - n*log(cosh(v/sqrt(n))))
        for strike in (-0.08, 0., 0.02, 0.17):
            payoff = np.maximum(forward(v1, i+j)-exp(strike)*forward(v2, k+l), 0)
            prices = np.array([(payoff*law).sum() for law in (f, g, lifted)])
            max_gap = max(max_gap, float(np.ptp(prices)))
    assert max_gap < 5e-15
    return dict(n=n, q=str(q), rho=rho, terminal_integer_match=True, swap_rank=rank,
                max_basis_error=diag_err, max_price_gap=max_gap,
                swap_relative_error=rel, first_block_moment=(moment*f).sum(),
                swap_first_moment=(moment*g).sum(), lift_first_moment=(moment*lifted).sum())


def monitoring_prices(n, q, v1, v2):
    """Undiscounted half-horizon claims on two unit-forward multipliers."""
    assert n % 2 == 0
    m = n//2
    joint = np.ones((1, 1))
    for j in range(m):
        p = np.zeros((j+2, j+2))
        p[:-1, :-1] += ((1-q)/2)*joint
        p[1:, 1:] += ((1-q)/2)*joint
        p[:-1, 1:] += (q/2)*joint
        p[1:, :-1] += (q/2)*joint
        joint = p
    mu = marginal(m)
    for axis in (0, 1):
        np.testing.assert_allclose(joint.sum(axis=axis), mu, rtol=0, atol=2e-14)
    def price_grid(v):
        scale = v/sqrt(n)
        return np.exp(scale*(2*np.arange(m+1)-m)-m*log(cosh(scale)))
    u, v = price_grid(v1), price_grid(v2)
    assert max(abs(mu@u-1), abs(mu@v-1)) < 1e-13
    payoff = np.maximum(u[:, None]-v[None, :], 0)
    original = float(np.sum(joint*payoff))
    swapped = float(np.sum(np.outer(mu, mu)*payoff))
    return original, swapped


def monitor_row(r):
    v1, v2, q = float(r["v1"]), float(r["v2"]), float(r["q"])
    original, swapped = monitoring_prices(int(r["n"]), q, v1, v2)
    assert 0 < original < swapped
    return dict(sample=r["sample"], year=r["year"], n=int(r["n"]), q=q, v1=v1, v2=v2,
                original=original, swap=swapped, ratio=swapped/original,
                gap_bp=10000*(swapped-original))

def fx_row(row):
    """Use the stored annual calibration only. No fitting to option prices."""
    n, rho = int(row["n"]), float(row["rho"])
    assert n % 2 == 0 and 0 < rho < 1
    a = n//2
    x = rho**2
    s = geom(a, x)
    energy = s*s
    # Each squared singular value x^t has triangular multiplicity.
    weights = np.repeat(x**np.arange(n+1), [1+min(t, n-t) for t in range(n+1)])
    assert abs(weights.sum()/energy-1) < 1e-12
    rank = int(np.searchsorted(np.cumsum(weights), .99*energy))+1
    assert weights[:rank-1].sum() < .99*energy <= weights[:rank].sum()
    return dict(sample=row["sample"], year=int(row["year"]), n=n, rho=rho, S_half=s,
                energy=energy, first_cut_rank_10pct=rank,
                k1_lower_10pct=ceil(.99*energy/2),
                lift_relative_error=sqrt(max(0., 1-geom(n, x)/energy)),
                swap_relative_error=sqrt(max(0., 2-2*geom(a, x*x)/energy)),
                original_half_correlation=rho, swapped_half_correlation=0)


def main():
    small = [check_law(n, q) for n in range(2, 13)
             for q in map(Fraction, ("0", "1/256", "1/16", "1/4", "1/2"))]
    write("atg_small", small)
    with (OUT/"fx_prices.csv").open(encoding="utf-8") as f:
        selected = [r for r in csv.DictReader(f) if r["label"] == "ATM"]
    rows = [fx_row(r) for r in selected]
    for q in (0., .001, .03, .5):
        np.testing.assert_allclose(monitoring_prices(2, q, .2, .2),
                                   np.array([q, .5])*np.tanh(.2/sqrt(2)), atol=1e-15, rtol=0)
    monitors = [monitor_row(r) for r in selected if r["n"] == "256"]
    assert len(monitors) == 48
    write("atg_monitor", monitors)
    assert len(rows) == len({(r["sample"], r["year"], r["n"]) for r in rows}) == 144
    write("atg_fx", rows)
    summary = []
    for sample in ("ECB_HKD", "H10_HKD", "ECB_GBP"):
        v = [r for r in rows if r["sample"] == sample and r["n"] == 256]
        assert len(v) == 16
        vals = {k: np.median([r[k] for r in v]) for k in
                ("S_half", "first_cut_rank_10pct", "k1_lower_10pct", "lift_relative_error", "swap_relative_error")}
        for k in ("ratio", "gap_bp"):
            vals["monitor_"+k] = np.median([r[k] for r in monitors if r["sample"] == sample])
        summary.append(dict(sample=sample, n=256, years=len(v), **vals))
    write("atg_summary", summary)
    print("55 exact terminal laws, 440 price triples, 144 grid checks, 48 midterm claims")
    print("max basis residual", max(r["max_basis_error"] for r in small))
    print("max price span", max(r["max_price_gap"] for r in small))


if __name__ == "__main__":
    main()
