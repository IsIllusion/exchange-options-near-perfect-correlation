"""Check the weighted relabelling lemma on explicit two-cut decompositions.

For the identity array I use U = partial transpose of swap, V = I - U.
The weighted target lives in the singular coordinates of the paper.
"""
import csv
from itertools import product
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def rank(x, second=False):
    if second:
        x = x.transpose(0, 3, 2, 1)
    r, c, p, q = x.shape
    return int(np.linalg.matrix_rank(x.reshape(r*c, p*q), tol=1e-11))


def energy(x):
    return np.sum(x*x)


def trial(a, b, q):
    # Pad each active alphabet to the same next power of two for this test.
    d = 1 << max(a, b).bit_length()
    assert d <= 8
    eye = np.eye(d)
    target = np.einsum("iu,jv->ijuv", eye, eye)
    u = np.einsum("ij,uv->ijuv", eye, eye)
    v = target-u
    flat_ranks = rank(u), rank(v, True)
    assert flat_ranks == (1, d*(d-1)//2)
    budget_sq = (energy(u)+energy(v))/energy(target)
    np.testing.assert_allclose(budget_sq, 3-2/d, rtol=0, atol=1e-14)

    rho = 1-2*q
    first = rho**np.arange(a+1)
    second = rho**np.arange(b+1)
    w = np.outer(first, second)
    expected = np.einsum("iu,jv->ijuv", np.diag(first), np.diag(second))
    denom = energy(expected)
    raw = []
    costs = []
    ranks = []
    for z, t in product(range(d), repeat=2):
        i, j = (np.arange(a+1)+z) % d, (np.arange(b+1)+t) % d
        # Before projection of the output coordinates.
        x, y = [h[np.ix_(i, j)]*w[:, :, None, None] for h in (u, v)]
        raw.append((energy(x)+energy(y))/denom)
        # Project the matching output axes after the same simultaneous shift.
        x, y = [h[:, :, i, :][:, :, :, j] for h in (x, y)]
        np.testing.assert_allclose(x+y, expected, rtol=0, atol=2e-15)
        costs.append((energy(x)+energy(y))/denom)
        ranks.append((rank(x), rank(y, True)))
        assert costs[-1] <= raw[-1]+1e-12
        assert all(i <= j for i, j in zip(ranks[-1], flat_ranks))
    np.testing.assert_allclose(np.mean(raw), budget_sq, rtol=0, atol=2e-14)
    assert min(costs) <= budget_sq+1e-13
    k = int(np.argmin(costs))
    return dict(a=a, b=b, rho=rho, padded_side=d, shifts=d*d,
                flat_kappa=np.sqrt(budget_sq), unshifted_kappa=np.sqrt(costs[0]),
                best_kappa=np.sqrt(costs[k]), shift_1=k//d, shift_2=k%d,
                best_rank_1=ranks[k][0], best_rank_2=ranks[k][1],
                mean_unprojected_squared_cost=np.mean(raw))


def main():
    rows = [trial(a, b, q) for a, b in [(2, 3), (3, 3), (5, 7), (7, 7)]
            for q in (1/256, 1/16, 1/4)]
    with (ROOT/"results/weighted_shifts.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(len(rows), "weighted laws,", sum(r["shifts"] for r in rows), "simultaneous shifts")


if __name__ == "__main__":
    main()
