"""Compare static pricing interfaces on the same 1,296 two-period digitals.

By default verify every method against the archived loss and payload.
Use --record to replace the local timing snapshot only on an intentional rerun.
"""
from argparse import ArgumentParser
from itertools import product
from math import ceil, log, sqrt
import platform
import sys
from time import perf_counter_ns
import numpy as np
from atg import marginal, write
from repair import basis, joint, low_block, pair
from midpoint import rows

A, Q = 32, .08
RHO = 1-2*Q
D = ceil(log(64)/(1-RHO**2))
BARRIERS = (10, 13, 15, 17, 20, 32)
QUERIES = np.array(list(product(BARRIERS, repeat=4))).T.copy()


def prefix(p):
    return p.cumsum(0).cumsum(1)


def methods():
    a, d = A, D
    p = joint(a, Q)
    c = prefix(p)
    i, j, u, v = QUERIES
    yield "time", 1, [c], lambda: c[i, u]*c[j, v]
    yield "swap", 1, [c], lambda: c[i, v]*c[u, j]
    # Store one copy of the real factors shared by the two sides.
    f = np.cumsum(np.sqrt(marginal(a))[:, None]*basis(a) *
                  RHO**(np.arange(a+1)/2), axis=0)
    h = prefix(low_block(a, RHO, d))
    core = np.einsum("ir,js->ijrs", f[:, :d], f[:, :d]).reshape(a+1, a+1, -1)
    def dot(left, right):
        return np.einsum("br,br->b", left, right)
    def low():
        return dot(core[i, j], core[u, v])
    def swap_tail():
        return c[i, v]*c[u, j]-h[i, v]*h[u, j]
    yield "square", d*d, [core], low
    yield "repaired", d*d, [core, c, h], lambda: low()+swap_tail()
    augmented = np.concatenate((core, f[:, None, d:]*f[None, :, :1]), axis=2)
    mass = f[:, 0].copy()
    def strip_tail():
        return swap_tail()-(c[i, v]-h[i, v])*mass[u]*mass[j]
    def strip():
        return dot(augmented[i, j], augmented[u, v])+strip_tail()
    yield "strip", d*d+a+1-d, [augmented, c, h, mass], strip
    # The same factors can be reassociated at evaluation time. Here we
    # allow scalar pairings across dates' two names. No dense core is stored.
    short = f[:, :d].copy()
    def shared():
        early = dot(short[i], short[u])
        late = dot(short[j], short[v])
        return early*late+(c[i, u]-early)*mass[j]*mass[v]+strip_tail()
    yield "shared", d*d+a+1-d, [short, c, h, mass], shared


def check_values(predictions):
    # A separate four-dimensional prefix checks every requested cashflow.
    p, h = joint(A, Q), low_block(A, RHO, D)
    m = marginal(A)
    truth, square = pair(p), pair(h)
    for name in ("time", "swap", "square", "repaired", "strip", "shared"):
        part = square
        if name in ("strip", "shared"):
            part = part+(p-h)[:, None, :, None]*np.outer(m, m)[None, :, None, :]
        if name == "time":
            raw = truth
        elif name == "swap":
            raw = truth.swapaxes(2, 3)
        elif name == "square":
            raw = square
        else:
            raw = part+(truth-part).swapaxes(2, 3)
        for axis in range(4):
            raw = raw.cumsum(axis)
        diff = abs(raw[tuple(QUERIES)]-predictions[name])
        assert np.max(diff) < 2e-14, (name, diff.max())


def run(record):
    out, predictions = [], {}
    for name, width, arrays, evaluate in methods():
        predictions[name] = evaluate()
        err = abs(predictions[name]-predictions["time"]).max()
        for _ in range(5):
            evaluate()
        times = []
        for _ in range(31):
            start = perf_counter_ns()
            evaluate()
            times.append((perf_counter_ns()-start)/1e6)
        med = float(np.median(times))
        print(name, "max gap", err, "median ms", med)
        out.append(dict(method=name, n=2*A, q=Q, d=D, width=width, queries=len(QUERIES.T),
                        payload_bytes=sum(x.nbytes for x in arrays), max_error=float(err),
                        median_ms=med, python=sys.version.split()[0], numpy=np.__version__,
                        system=platform.system(), processor=platform.processor()))
    check_values(predictions)
    if record:
        write("query_cost", out)
    archive = rows("query_cost")
    assert len(archive) == len(out)
    for r, s in zip(out, archive):
        for k in ("method", "n", "q", "d", "width", "queries", "payload_bytes"):
            assert str(r[k]) == s[k]
        assert abs(r["max_error"]-float(s["max_error"])) < 2e-14
    print("All queries, payloads and archived errors verified. Timings vary by run.")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--record", action="store_true", help="replace the archived timings")
    run(parser.parse_args().record)
