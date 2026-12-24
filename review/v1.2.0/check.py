"""Independent referee checks for commit 204a3ac. No manuscript code imported.

Python >= 3.10, NumPy. Small cases use rational arithmetic. Large half-date
calls use a separate quadrature of the binomial generating function. Run
without -O. With --write, replace only the two CSVs in this directory.
"""
from fractions import Fraction as Q
from pathlib import Path
from itertools import product
from math import ceil, comb, cosh, erfc, exp, log, log1p, pi, sqrt, tanh
import argparse
import csv
import numpy as np

HERE = Path(__file__).resolve().parent


def indices(m):
    return range(m + 1)


def mu(m, j):
    return Q(comb(m, j), 2**m)


def joint(a, q):
    # Multinomial sum, with l equal to the number of simultaneous up moves.
    p, r = (1-q)/2, q/2
    out = {}
    for i, u in product(indices(a), repeat=2):
        out[i, u] = sum(comb(a, i)*comb(i, l)*comb(a-i, u-l) *
                        p**(a-i-u+2*l)*r**(i+u-2*l)
                        for l in range(max(0, i+u-a), min(i, u)+1))
    return out


def sign_sum(a, i, r):
    return sum((-1)**(r-k)*comb(i, k)*comb(a-i, r-k) for k in indices(r))


def truncate(a, rho, d):
    return {(i, u): mu(a, i)*mu(a, u)*sum(
        rho**r * sign_sum(a, i, r)*sign_sum(a, u, r)/comb(a, r)
        for r in range(d)) for i, u in product(indices(a), repeat=2)}


def matrix_rank(table, rows):
    cols = [i for i in range(4) if i not in rows]
    def take(x, ax):
        return tuple(x[a] for a in ax)
    r = sorted({take(x, rows) for x in table})
    c = sorted({take(x, cols) for x in table})
    data = {(take(x, rows), take(x, cols)): v for x, v in table.items()}
    mat = [[data[i, j] for j in c] for i in r]
    rank = 0
    for j in range(len(c)):
        pivot = next((i for i in range(rank, len(r)) if mat[i][j]), None)
        if pivot is None:
            continue
        mat[rank], mat[pivot] = mat[pivot], mat[rank]
        for i in range(rank+1, len(r)):
            if mat[i][j]:
                m = mat[i][j]/mat[rank][j]
                mat[i] = [v-m*w for v, w in zip(mat[i], mat[rank])]
        rank += 1
    return rank


def append(table, q):
    z = {}
    for (i, j, u, v), mass in table.items():
        for (s, t), w in joint(1, q).items():
            key = (i, j+s, u, v+t)
            z[key] = z.get(key, 0)+mass*w
    return z


def marginal(z, terminal):
    out = {}
    for (i, j, u, v), w in z.items():
        key = (i+j, u+v) if terminal else (i, u)
        out[key] = out.get(key, 0)+w
    return out


def case(a, q, d, odd, extend):
    rho, b = 1-2*q, a+odd
    p, h = joint(a, q), truncate(a, rho, d)
    assert truncate(a, rho, a+1) == p
    u, v, t = {}, {}, {}
    for i, j, k, l in product(indices(a), repeat=4):
        idx = (i, j, k, l)
        t[idx] = p[i, k]*p[j, l]
        u[idx] = h[i, k]*h[j, l]
        v[idx] = p[i, l]*p[j, k]-h[i, l]*h[j, k]
        if extend:  # Add the remaining r modes on s=0, then swap the new residual.
            u[idx] += (p[i, k]-h[i, k])*mu(a, j)*mu(a, l)
            v[idx] -= (p[i, l]-h[i, l])*mu(a, j)*mu(a, k)
    if odd:
        u, v, t = (append(z, q) for z in (u, v, t))
    z = {i: u[i]+v[i] for i in t}
    if (a, q, d, odd, extend) == (2, Q(1, 4), 2, 0, False):
        assert z[0, 1, 2, 1] == -Q(7, 1024)
    assert marginal(z, True) == joint(a+b, q)
    assert marginal(z, False) == (p if extend else h)
    ref = {(i,j,k,l): mu(a,i)*mu(b,j)*mu(a,k)*mu(b,l) for i,j,k,l in z}

    def ip(x, y):
        return sum(x[i]*y[i]/ref[i] for i in x)

    assert ip(u, v) >= 0
    err = {i: z[i]-t[i] for i in t}
    loss = ip(err, err)/ip(t, t)
    x = rho*rho
    den = sum(x**r for r in indices(a))**2
    forecast = 2*sum((x**(r+s) for r, s in product(indices(a), repeat=2)
                      if r != s and max(r, s) >= d and not (extend and s == 0)), Q(0))/den
    if odd:
        assert loss <= (1+x)*forecast
    else:
        assert loss == forecast and ip(z, z) == den and ip(u, v) == 0
    ru, rv = matrix_rank(u, (0, 1)), matrix_rank(v, (0, 3))
    assert ru <= (1+odd)*(d*d+(a+1-d)*extend)
    assert rv <= (1+odd)*(2+extend)
    if extend:
        assert 2*max(ru, rv) >= matrix_rank({(i,0,k,0): w for (i,k), w in p.items()},
                                           (0, 1)) == a+1
    return dict(n=a+b, q=str(q), d=d, strip=int(extend), rank1=ru, rank2=rv,
                loss_sq=str(loss), min_mass=str(min(z.values())))


def half(a, q, d, vol):
    # Gauss-Chebyshev integrates the degree-(a-1) polynomials exactly
    # in exact arithmetic. All terms in the omitted tail are nonnegative.
    m = (a+1)//2
    s = vol/sqrt(2*a)
    theta = (np.arange(m)+.5)*(pi/m)
    p = .5*(1-np.cos(theta)/cosh(s))
    rho = 1-2*q
    normal = tanh(s)/2
    price = normal*np.mean(-np.expm1(a*np.log1p(-2*q*p))/p)
    # Full generating polynomial minus its first d terms. Check cancellation.
    weights = np.exp(a*np.log1p(-p))
    rem = np.exp(a*np.log1p(-2*q*p))-weights
    for r in range(1, d):
        weights *= ((a-r+1)/r)*rho*p/(1-p)
        rem -= weights
    assert np.min(rem) > -2e-13
    extra = normal*np.mean(rem/p)
    return float(price), float(extra)


def explicit(a, q, d, vol):
    # Direct marginal check, independent of quadrature.
    p, h = joint(a, q), truncate(a, 1-2*q, d)
    scale = vol/sqrt(2*a)
    grid = [exp((2*i-a)*scale-a*log(cosh(scale))) for i in indices(a)]
    def call(law):
        return sum(float(w)*max(grid[i]-grid[u], 0) for (i, u), w in law.items())
    return call(p), call(h)-call(p)


def paths():
    for a in range(1, 10):
        for d in range(1, a+2):
            for q in (Q(1, 16), Q(1, 4)):
                exact = explicit(a, q, d, .2)
                approx = half(a, float(q), d, .2)
                assert max(abs(x-y) for x, y in zip(exact, approx)) < 2e-14
    print("108 direct half-date checks against quadrature passed")
    for delta in (.5, .25, .1):
        t = log(2/delta)
        limit = exp(-t)/sqrt(pi*t)-erfc(sqrt(t))
        for exponent in (8, 12, 16, 20):
            n = 2**exponent
            a, q = n//2, n**(-.25)
            d = min(a+1, ceil(2*t/(4*q*(1-q))))
            c, extra = half(a, q, d, .2)
            rel = extra/c
            assert 0 < rel <= 1/(exp(-log1p(-2*q)*d)-1)
            yield dict(delta=delta, n=n, q=q, d=d, tree=f"{c:.12g}",
                       corrected=f"{c+extra:.12g}", relative_bias=f"{rel:.10f}",
                       limiting_bias=f"{limit:.10f}")


def check(name, rows, write):
    path = HERE/name
    if write:
        with path.open('w', encoding='utf-8', newline='') as f:
            out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
            out.writeheader()
            out.writerows(rows)
    with path.open(encoding='utf-8', newline='') as f:
        saved = list(csv.DictReader(f))
    assert len(saved) == len(rows)
    for expected, actual in zip(saved, rows):
        for k, v in actual.items():
            if k in {'tree', 'corrected', 'relative_bias', 'limiting_bias'}:
                assert abs(float(expected[k])-float(v)) < 2e-9
            else:
                assert expected[k] == str(v)
    print(name, len(rows), 'rows verified')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    checks = [case(a, q, d, odd, strip) for a in range(1, 5)
              for q in (Q(1,32), Q(1,8), Q(1,4), Q(3,8)) for d in range(1, a+2)
              for odd in (0, 1) for strip in (False, True)]
    check('finite.csv', checks, args.write)
    check('midpoint.csv', list(paths()), args.write)
