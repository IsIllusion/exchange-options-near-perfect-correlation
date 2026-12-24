"""Terminal-preserving compression. Run after verify.py from any directory.

Small grids use dense arrays, including the odd-step extension. On larger
even grids we sum the three signed products by polynomial convolution.
The construction here uses the explicit single-cut rectangle, not an
implementation of the asymptotic crossing theorem.
"""
from functools import lru_cache
from math import comb, cosh, exp, log, sqrt
import csv
import numpy as np
from atg import OUT, marginal, write


def joint(m, q):
    """Recompute a paired count law by the four positive updates."""
    p = np.ones((1, 1))
    for t in range(m):
        new = np.zeros((t + 2, t + 2))
        new[:-1, :-1] += ((1-q)/2) * p
        new[1:, 1:] += ((1-q)/2) * p
        new[1:, :-1] += (q/2) * p
        new[:-1, 1:] += (q/2) * p
        p = new
    return p


@lru_cache(None)
def basis(a):
    """Krawtchouk functions multiplied by sqrt(mu), in ascending degree."""
    mat = np.array([[sum((-1)**(r-t)*comb(i, t)*comb(a-i, r-t)
                         for t in range(r+1))/sqrt(comb(a, r))
                     for r in range(a+1)] for i in range(a+1)])
    mat *= np.sqrt(marginal(a))[:, None]
    np.testing.assert_allclose(mat.T @ mat, np.eye(a+1), rtol=0, atol=3e-14)
    return mat


def low_block(a, rho, d):
    k = basis(a)[:, :d] * np.sqrt(marginal(a))[:, None]
    return np.einsum("ir,r,jr->ij", k, rho**np.arange(d), k)


def losses(a, rho, d):
    w = rho**(2*np.arange(a+1))
    tail = np.outer(w, w)
    energy = tail.sum()
    tail[:d, :d] = 0
    off = tail.copy()
    np.fill_diagonal(off, 0)
    return sqrt(tail.sum()/energy), sqrt(2*off.sum()/energy)


def pair(p):
    return p[:, None, :, None] * p[None, :, None, :]


def append_sign(raw, q):
    z = np.zeros(tuple(m+i%2 for i, m in enumerate(raw.shape)))
    for (j, v), weight in np.ndenumerate(joint(1, q)):
        z[:, j:j+raw.shape[1], :, v:v+raw.shape[3]] += weight*raw
    return z


def dense(n, q, d):
    a, b, rho = n//2, (n+1)//2, 1-2*q
    p, h = joint(a, q), low_block(a, rho, d)
    u = pair(h)
    v = (pair(p)-u).swapaxes(2, 3)
    if (n, q, d) == (4, .25, 2):
        # A unit budget permits signed entries even after terminal repair.
        assert abs((u+v)[0, 1, 2, 1] + 7/1024) < 1e-16
    true = pair(p)
    if b > a:
        u, v, true = (append_sign(x, q) for x in (u, v, true))
    out = np.zeros((n+1, n+1))
    i, j, k, l = np.indices(true.shape)
    np.add.at(out, (i+j, k+l), u+v)
    gap = float(abs(out-joint(n, q)).max())
    assert gap < 1e-14
    mu = np.outer(marginal(a), marginal(b))
    scale = np.sqrt(mu[:, :, None, None]*mu[None, None, :, :])
    u, v, t = (x/scale for x in (u, v, true))
    su, sv = u.reshape(mu.size, -1), v.swapaxes(1, 3).reshape(mu.size, -1)
    ru, rv = (int(np.linalg.matrix_rank(x, tol=1e-11)) for x in (su, sv))
    factor = 1 + n%2
    assert ru <= factor*d*d and rv <= factor*2
    err = sqrt(np.sum((t-u-v)**2)/np.sum(t*t))
    kap = sqrt((np.sum(u*u)+np.sum(v*v))/np.sum((u+v)**2))
    assert kap <= 1+2e-13
    _, even_err = losses(a, rho, d)
    if n%2:
        assert err <= sqrt(1+rho*rho)*even_err + 2e-13
    else:
        assert abs(err-even_err) < 2e-13 and abs(kap-1) < 2e-13
    return dict(n=n, q=q, d=d, rank_u=ru, rank_v=rv, kappa=kap, loss=err,
                even_loss=even_err, terminal_gap=gap, min_entry=float(((u+v)*scale).min()))


def compare(rows, delta):
    r = rows[0]
    n, q = int(r["n"]), float(r["q"])
    a, rho = n//2, 1-2*q
    assert n == 2*a
    d = next(t for t in range(1, a+2) if losses(a, rho, t)[1] <= delta)
    before, after = losses(a, rho, d)
    p, h = joint(a, q), low_block(a, rho, d)
    # Terminal sums turn across-block products into bivariate convolutions,
    # also when the second asset's block labels have been interchanged.
    shape = (n+1, n+1)
    fp, fh = (np.fft.rfft2(x, s=shape, axes=(0, 1)) for x in (p, h))
    def square(f):
        return np.fft.irfft2(f*f, s=shape, axes=(0, 1))
    base = square(fh)
    fix = np.fft.irfft2((fp-fh)*(fp+fh), s=shape, axes=(0, 1))
    repaired = base+fix
    direct = joint(n, q)
    gap = float(np.max(abs(repaired-direct)))
    assert gap < 1e-14
    def grid(v):
        return np.exp(v*(2*np.arange(n+1)-n)/sqrt(n) - n*log(cosh(v/sqrt(n))))
    x, y = grid(float(r["v1"])), grid(float(r["v2"]))
    for row in rows:
        strike = float(row["k"])
        payoff = np.maximum(x[:, None]-exp(strike)*y[None, :], 0)
        tree, low, fixed = (float(np.sum(payoff*t)) for t in (direct, base, repaired))
        assert tree > 0 and abs(fixed-tree) < 1e-13
        assert abs(tree-float(row["tree"])) < 1e-13
        if r["sample"] == "ECB_HKD" and r["year"] == "2015" and strike == .01:
            # Independent check of the negative truncated value at this strike.
            # Sum directly over the first pair and a shifted payoff submatrix.
            direct_low = sum(h[i, u] * np.sum(h * payoff[i:i+a+1, u:u+a+1])
                             for i, u in np.ndindex(h.shape))
            assert direct_low < 0 and abs(low-direct_low) < 1e-14
        bench = float(row["benchmark"])
        yield dict(sample=r["sample"], year=r["year"], n=n, q=q, delta=delta,
                   d=d, width=max(d*d, 2 if d <= a else 0), low_loss=before,
                   repair_loss=after, label=row["label"], k=strike, benchmark=bench,
                   tree=tree, low_price=low, repaired_price=fixed,
                   low_ratio=low/bench, tree_ratio=tree/bench, repair_ratio=fixed/bench,
                   terminal_gap=gap, price_gap=abs(fixed-tree))


def main():
    tests = [dense(n, q, d) for n in range(2, 14)
             for q in (0., 1/256, 1/16, 1/4, 1/2) for d in range(1, n//2+2)]
    write("repair_small", tests)
    print(len(tests), "dense tests. Maximum terminal mass error",
          max(r["terminal_gap"] for r in tests))
    groups = {}
    with (OUT/"fx_prices.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["n"] == "256":
                groups.setdefault((r["sample"], r["year"]), []).append(r)
    assert len(groups) == 48 and all(len(g) == 4 for g in groups.values())
    checks = [r for g in groups.values() for r in compare(g, .25)]
    write("repair_fx", checks)
    print(len(checks), "FX prices. Maximum absolute pricing error",
          max(r["price_gap"] for r in checks))
    for sample in ("ECB_HKD", "H10_HKD", "ECB_GBP"):
        wing = [r for r in checks if r["sample"] == sample and r["label"] == "100_log_bp"]
        print(sample, {key: float(np.median([r[key] for r in wing]))
                       for key in ("d", "width", "low_loss", "repair_loss",
                                   "tree_ratio", "low_ratio", "repair_ratio")})


if __name__ == "__main__":
    main()
