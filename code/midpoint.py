"""Midpoint exchange prices, strip checks and a finite error certificate.

Run after verify.py, atg.py and repair.py. All amounts use unit forwards.
"""
from math import ceil, cosh, erfc, exp, expm1, log, log1p, pi, sqrt, tanh
from statistics import median
import csv
import numpy as np
from atg import OUT, marginal, write
from repair import joint, low_block, pair, append_sign, losses


def rows(name):
    with (OUT / (name+".csv")).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def price_grid(n, v):
    a = n//2
    return np.exp((2*np.arange(a+1)-a)*v/sqrt(n)-a*log(cosh(v/sqrt(n))))


def premium(p, x, y, k=0.):
    return float(np.sum(p*np.maximum(x[:, None]-exp(k)*y[None, :], 0.)))


def gaussian(w, k):
    z = k/w
    return (erfc((z-w/2)/sqrt(2))-exp(k)*erfc((z+w/2)/sqrt(2)))/2


def envelope(n, q, v):
    a = n//2
    return sqrt(q*a/n)*v*exp(.5*v*v*a/n)


def cutoff(n, q, d, v1, v2, k_max, tol):
    # One ex ante cutoff for every k <= k_max. No tree valuations as inputs.
    w = sqrt((n//2)/n*((1-q)*(v1-v2)**2+q*(v1+v2)**2))
    scale = exp(k_max/2)*sqrt(envelope(n, q, v1)*envelope(n, q, v2))
    D = ceil(log1p(scale/(tol*gaussian(w, k_max)))/(-log1p(-2*q)))
    return min(n//2+1, max(d, D))


def tail_factor(q, D, a):
    return 0. if D > a else 1/expm1(-D*log1p(-2*q))


def strip_loss(a, rho, d, D):
    x = rho**(2*np.arange(a+1))
    tail = np.outer(x, x)
    tail[:d, :d] = 0
    tail[d:D, 0] = 0
    np.fill_diagonal(tail, 0)
    return sqrt(2*tail.sum())/x.sum()


def dense(n, q, d, D):
    # Materialise both terms. Check contraction, ranks and loss independently.
    a, b, rho = n//2, (n+1)//2, 1-2*q
    p, h, g = joint(a, q), low_block(a, rho, d), low_block(a, rho, D)
    late = np.outer(marginal(a), marginal(a))
    u = pair(h)+(g-h)[:, None, :, None]*late[None, :, None, :]
    t = pair(p)
    v = (t-u).swapaxes(2, 3)
    if b > a:
        u, v, t = (append_sign(z, q) for z in (u, v, t))
    early = (u+v).sum(axis=(1, 3))
    out = np.zeros((n+1, n+1))
    i, j, k, l = np.indices(t.shape)
    np.add.at(out, (i+j, k+l), u+v)
    gap = float(abs(out-joint(n, q)).max())
    egap = float(abs(early-g).max())
    assert max(gap, egap) < 2e-14
    mu = np.outer(marginal(a), marginal(b))
    scale = np.sqrt(mu[:, :, None, None]*mu[None, None, :, :])
    u, v, t = (z/scale for z in (u, v, t))
    ru, rv = (int(np.linalg.matrix_rank(z.reshape(mu.size, -1), tol=1e-11))
              for z in (u, v.swapaxes(1, 3)))
    mult = 1+n%2
    assert ru <= mult*(d*d+D-d) and rv <= mult*(2+int(D>d))
    loss = sqrt(np.sum((u+v-t)**2)/np.sum(t*t))
    kappa = sqrt((np.sum(u*u)+np.sum(v*v))/np.sum((u+v)**2))
    ref = strip_loss(a, rho, d, D)
    assert ref <= losses(a, rho, d)[1]+1e-14
    assert kappa <= 1+2e-13
    if n%2:
        assert loss <= sqrt(1+rho*rho)*ref+2e-13
    else:
        assert max(abs(loss-ref), abs(kappa-1)) < 2e-13
    return dict(n=n, q=q, d=d, D=D, rank_u=ru, rank_v=rv, kappa=kappa,
                loss=loss, even_loss=ref, early_gap=egap, terminal_gap=gap)


def quadrature(a, q, cuts, vol=.2):
    # Integrate both polynomials with the midpoint Chebyshev nodes.
    m = (a+1)//2
    s = vol/sqrt(2*a)
    theta = (np.arange(m)+.5)*(pi/m)
    p = (np.sin(theta/2)**2+np.sinh(s/2)**2)/cosh(s)
    c = tanh(s)/2
    logfull = a*np.log1p(-2*q*p)
    price = c*np.mean(-np.expm1(logfull)/p)
    # The degree-zero subtraction is most delicate at the smallest nodes.
    term = np.exp(a*np.log1p(-p))
    rem = np.exp(logfull)*(-np.expm1(a*np.log1p(-(1-2*q)*p/(1-2*q*p))))
    ratio = (1-2*q)*p/(1-p)
    tail = {}
    for r in range(max(cuts)):
        if r:
            term *= ((a-r+1)/r)*ratio
            rem -= term
        if r+1 in cuts:
            assert rem.min() > -5e-13
            tail[r+1] = float(c*np.mean(rem/p))
    return float(price), tail


def paths():
    for delta in (.5, .25, .1):
        t = log(2/delta)
        limit = exp(-t)/sqrt(pi*t)-erfc(sqrt(t))
        for exponent in (8, 12, 16, 20, 22):
            n = 2**exponent
            a, q = n//2, n**(-.25)
            lam = -log1p(-2*q)
            d = min(a+1, ceil(2*t/(4*q*(1-q))))
            D = min(a+1, max(d, ceil(2*log(1/q)/lam)))
            c, tail = quadrature(a, q, {d, D})
            bd, bD = tail[d]/c, tail[D]/c
            assert 0 <= bD <= bd <= tail_factor(q, d, a)
            assert bD <= tail_factor(q, D, a)
            yield dict(delta=delta, n=n, q=q, d=d, D=D, tree=c,
                       gaussian=gaussian(.2*sqrt(2*q), 0), bias=bd, strip_bias=bD,
                       limit=limit, strip_cap=tail_factor(q, D, a))


def compare(n, q, d, v1, v2, sample, year, tol=1.e-4):
    a, rho = n//2, 1-2*q
    w = sqrt(a/n*((1-q)*(v1-v2)**2+q*(v1+v2)**2))
    D = cutoff(n, q, d, v1, v2, w, tol)
    p, h, g = joint(a, q), low_block(a, rho, d), low_block(a, rho, D)
    x, y = price_grid(n, v1), price_grid(n, v2)
    c1, c2 = premium(p, x, x), premium(p, y, y)
    env = sqrt(envelope(n, q, v1)*envelope(n, q, v2))
    assert sqrt(c1*c2) <= env+1e-14
    for z in (-1., -.5, 0., .5, 1.):
        k, bench = z*w, gaussian(w, z*w)
        t, low, aug = (premium(law, x, y, k) for law in (p, h, g))
        for H, c, depth in ((h, low, d), (g, aug, D)):
            e1, e2 = premium(H, x, x)-c1, premium(H, y, y)-c2
            cap = exp(k/2)*sqrt(max(0., e1)*max(0., e2))
            assert min(e1, e2) >= -2e-14 and abs(c-t) <= cap+2e-14
            assert cap <= exp(k/2)*sqrt(c1*c2)*tail_factor(q, depth, a)+2e-14
        bound = exp(k/2)*env*tail_factor(q, D, a)/bench
        assert abs(aug-t) <= bound*bench+2e-14 and bound <= tol+1e-14
        yield dict(sample=sample, year=year, n=n, q=q, v1=v1, v2=v2, z=z, k=k,
                   d=d, D=D, tol=tol, benchmark=bench, tree=t, base=low, strip=aug,
                   base_error=abs(low-t)/bench, strip_error=abs(aug-t)/bench,
                   tree_error=abs(t-bench)/bench, certificate=bound,
                   loss=strip_loss(a, rho, d, D))


def main():
    small = [dense(n, q, d, D) for n in range(2, 14)
             for q in (1/256, 1/16, 1/4) for d in range(1, n//2+2)
             for D in range(d, n//2+2)]
    write("strip_small", small)
    print(len(small), "dense cases, maximum marginal discrepancy",
          max(max(r["early_gap"], r["terminal_gap"]) for r in small))
    count = 0
    for a in range(1, 17):
        for q in (1/256, 1/16, 1/4):
            x = price_grid(2*a, .2)
            t = premium(joint(a, q), x, x)
            c, tails = quadrature(a, q, set(range(1, a+2)))
            assert abs(c-t) < 2e-14
            for d, tail in tails.items():
                assert abs(c+tail-premium(low_block(a, 1-2*q, d), x, x)) < 2e-14
                count += 1
    print(count, "direct marginal comparisons")
    # The off-forward error can have the opposite sign, even for equal vols.
    for q in (1/256, 1/16, 1/4):
        x = price_grid(4, .2)
        diff = premium(low_block(2, 1-2*q, 2), x, x, .2)-premium(joint(2, q), x, x, .2)
        assert diff < 0 and abs(diff+(1-2*q)**2*(x[2]-x[1])/16) < 1e-15
    seq = list(paths())
    write("midpoint_path", seq)
    fx = {(r["sample"], r["year"]): r for r in rows("atg_monitor")}
    data = []
    for r in rows("repair_fx"):
        if r["label"] != "ATM":
            continue
        key = (r["sample"], r["year"])
        f = fx[key]
        group = list(compare(256, float(f["q"]), int(r["d"]),
                             float(f["v1"]), float(f["v2"]), *key))
        assert abs(group[2]["tree"]-float(f["original"])) < 1e-13
        assert group[2]["loss"] <= float(r["repair_loss"])+1e-13
        data.extend(group)
    assert len(data) == 240
    write("midpoint_fx", data)
    for name in ("ECB_HKD", "H10_HKD", "ECB_GBP"):
        block = [r for r in data if r["sample"] == name]
        print(name, "median d,D, max base,strip,tree,cap, years with full strip",
              *(median(r[k] for r in block) for k in ("d", "D")),
              *(max(r[k] for r in block) for k in
                ("base_error", "strip_error", "tree_error", "certificate")),
              sum(r["D"]==129 for r in block)//5)
    # Unequal volatilities in both directions with h^2 proportional to q.
    stress = [r for n in (64, 65, 256, 257)
              for q in (.01, .025, .05, .10, .2) for sign in (-1, 1)
              for r in compare(n, q, min(n//2+1, ceil(log(64*(1+n%2))/(4*q*(1-q)))),
                               .2*(1+sign*sqrt(q)), .2, "synthetic", 0)]
    write("midpoint_unequal", stress)
    print(len(stress), "unequal-volatility tests. Maximum scaled errors",
          *(max(r[k] for r in stress) for k in ("base_error", "strip_error")))


if __name__ == "__main__":
    main()
