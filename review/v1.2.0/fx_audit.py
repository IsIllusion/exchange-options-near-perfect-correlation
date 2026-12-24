"""Rebuild the 256-step FX diagnostics from raw spot observations.

Does not import the paper's calibration, price, spectral or correction code.
Reads archived outputs only after each candidate has been computed.
"""
from csv import DictReader
from math import comb, erfc, exp, sqrt
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]


def rows(path):
    with (ROOT/path).open(encoding="utf-8") as f:
        return list(DictReader(f))


def returns(sample):
    fed = sample.startswith("H10")
    obs = []
    for row in rows("data/h10.csv" if fed else "data/ecb.csv"):
        if fed:
            if not row["USD_per_EUR"]:
                assert not row["HKD_per_USD"]
                continue
            usd = float(row["USD_per_EUR"])
            other = usd*float(row["HKD_per_USD"])
        else:
            usd, other = float(row["USD"]), float(row[sample[-3:]])
        obs.append((int(row["Date"][:4]), usd, other))
    values = np.array(obs)
    r = -np.diff(np.log(values[:, 1:]), axis=0)
    assert len(r) == (4001 if fed else 4097)
    for y in range(2010, 2026):
        part = r[values[1:, 0] == y]
        cov = 252*np.cov(part, rowvar=False, ddof=1)
        v1, v2 = np.sqrt(np.diag(cov))
        yield str(y), v1, v2, cov[0,1]/(v1*v2), np.std(part[:,0]-part[:,1], ddof=1)*sqrt(252)


def pair(n, q):
    # Conditional on i up moves, the other asset loses Bin(i,q) and
    # gains an independent Bin(n-i,q). The two counts are convolved.
    mass = np.array([comb(n, i)/2**n for i in range(n+1)])
    probs = [np.array([comb(i,j)*q**j*(1-q)**(i-j) for j in range(i+1)])
             for i in range(n+1)]
    p = np.array([mass[i]*np.convolve(probs[i][::-1], probs[n-i])
                  for i in range(n+1)])
    assert abs(p.sum()-1) < 1e-13
    return (p+p.T)/2, mass


def conv_square(p):
    # Ordinary polynomial products with no FFT or lattice recursion.
    out = np.zeros((2*len(p)-1,)*2)
    for j in range(len(p)):
        for k in range(j+1):
            out[j+k] += (1+(k < j))*np.convolve(p[j], p[k])
    return out


def payoff(n, steps, v1, v2, strike):
    signs = 2*np.arange(steps+1)-steps
    def asset(v):
        r = v/sqrt(n)
        return np.exp(signs*r-steps*np.log(np.cosh(r)))
    return np.maximum(asset(v1)[:,None]-exp(strike)*asset(v2)[None,:], 0)


def normal(k, w):
    return (erfc((k/w-w/2)/sqrt(2))-exp(k)*erfc((k/w+w/2)/sqrt(2)))/2


def audit():
    n, a = 256, 128
    ref = {(r["sample"], r["year"], r["label"]): r for r in rows("results/repair_fx.csv")}
    monitor = {(r["sample"], r["year"]): r for r in rows("results/atg_monitor.csv")}
    seen = set()
    negative = 0
    worst = {k: 0. for k in ("q", "tree", "benchmark", "low_price", "repaired_price", "half")}
    for name in ("ECB_HKD", "H10_HKD", "ECB_GBP"):
        ratios = []
        for y, v1, v2, rho, w in returns(name):
            q = float((1-rho)/2)
            p, mu = pair(a, q)
            direct, _ = pair(n, q)
            half = np.sum(p*payoff(n, a, v1, v2, 0))
            worst["half"] = max(worst["half"], abs(half-float(monitor[name, y]["original"])))
            scale = np.sqrt(np.outer(mu, mu))
            vals, vecs = np.linalg.eigh(p/scale)
            vals, vecs = vals[::-1], vecs[:, ::-1]
            assert np.max(abs(vals-rho**np.arange(a+1))) < 3e-13
            weights = np.outer(vals**2, vals**2)
            total = weights.sum()
            np.fill_diagonal(weights, 0)
            d = next(j for j in range(1, a+2)
                     if 2*(weights.sum()-weights[:j, :j].sum()) <= .25**2*total)
            h = ((vecs[:, :d]*vals[:d]) @ vecs[:, :d].T)*scale
            truncated = conv_square(h)
            for label, k in (("ATM", 0), ("one_sd", w), ("50_log_bp", .005), ("100_log_bp", .01)):
                f = payoff(n, n, v1, v2, k)
                tree = float(np.sum(direct*f))
                low = float(np.sum(truncated*f))
                gauss = normal(k, w)
                key = (name, y, label)
                seen.add(key)
                old = ref[key]
                assert int(old["d"]) == d
                for field, value in (("q", q), ("tree", tree), ("benchmark", gauss),
                                     ("low_price", low), ("repaired_price", tree)):
                    worst[field] = max(worst[field], abs(value-float(old[field])))
                negative += int(low < 0)
                if label == "100_log_bp":
                    ratios.append((tree/gauss, low/gauss))
        print(name, "median original/truncated", np.median(ratios, axis=0).round(4))
    assert seen == set(ref) and len(seen) == 192 and negative == 8
    print("192 prices, 48 early fixings, 8 negative after truncation")
    print("Maximum absolute discrepancies", {k: f"{v:.3g}" for k, v in worst.items()})
    assert max(worst.values()) < 1e-11


if __name__ == "__main__":
    audit()
