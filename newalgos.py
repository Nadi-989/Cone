"""Cone Snail Optimizer (CSNO). Signature: CSNO(ev, rng, n=30). Terminated by the shared
function-evaluation budget held in `ev`."""
import numpy as np
from core import init_pop, clip, levy


def _rand_others(rng, n, k):
    """k index columns, each a random index different from the row index i."""
    out = []
    for _ in range(k):
        r = rng.integers(0, n - 1, n)
        r = r + (r >= np.arange(n))
        out.append(r)
    return out


def CSNO(ev, rng, n=30, K=4, pmin=0.05, c=0.1, top=0.2, ops=(0, 1, 3), adapt_mix=False, adapt_dose=True, log=None, credit="count"):
    """Cone Snail Optimizer. Three toxin operators (index 0 harpoon, 1 net, 3 lure) are applied with equal
    probability; dose F and envenomation depth CR are learned from successful strikes.
    Components that were examined and NOT retained are kept behind switches for the ablation study:
    ops including 2 (defensive toxin), adapt_mix=True (adaptive mixture; credit="count" or "gain")."""
    p = ev.p; d = p.dim
    X, F = init_pop(ev, n, rng)
    allowed = np.zeros(K, bool); allowed[list(ops)] = True
    Ka = int(allowed.sum())
    prob = np.where(allowed, 1.0 / Ka, 0.0)
    muF, muCR = 0.5, 0.5
    ntop = max(2, int(round(top * n)))
    while not ev.done:
        tau = ev.tau
        order = np.argsort(F)
        elite = X[order[:ntop]]
        centroid = elite.mean(0)
        op = rng.choice(K, n, p=prob)
        dose = np.clip(muF + 0.1 * rng.standard_cauchy(n), 0.05, 1.0)[:, None]
        depth = np.clip(rng.normal(muCR, 0.1, n), 0.0, 1.0)
        r1, r2, r3 = _rand_others(rng, n, 3)
        V = np.empty_like(X)
        # toxin 0: harpoon strike (hook-and-line) on a prey chosen among the fittest
        tgt = elite[rng.integers(0, ntop, n)]
        V1 = X + dose * (tgt - X) + dose * (X[r1] - X[r2])
        # toxin 1: net engulfment after sedating the shoal (contracting around the elite centroid)
        V2 = centroid + (1 - tau) * rng.standard_normal((n, d)) * (X - centroid) + dose * (X[r1] - X[r2]) * tau
        # toxin 2 (not retained): defensive venom, a recoil away from a poorer solution with a heavy-tailed jump
        worse = X[order[rng.integers(n // 2, n, n)]]
        V3 = X + dose * (X - worse) * rng.random((n, 1)) + 0.05 * (1 - tau) * levy(rng, (n, d)) * (p.ub - p.lb) * 0.1
        # toxin 3: chemical lure (mimicry), prey are drawn from elsewhere in the population
        V4 = X[r1] + dose * (X[r2] - X[r3])
        for k, Vk in enumerate((V1, V2, V3, V4)):
            m = op == k
            V[m] = Vk[m]
        mask = rng.random((n, d)) < depth[:, None]
        mask[np.arange(n), rng.integers(0, d, n)] = True
        U = np.where(mask, V, X)
        # a coordinate outside the box is placed half-way between the violated bound and the parent
        lo, hi = U < p.lb, U > p.ub
        U = np.where(lo, (p.lb + X) / 2, U); U = np.where(hi, (p.ub + X) / 2, U)
        FU = ev(U)
        win = FU < F
        gain = np.where(win, F - FU, 0.0)
        if win.any() and adapt_dose:
            w = gain[win] / gain[win].sum() if gain[win].sum() > 0 else np.full(win.sum(), 1 / win.sum())
            sf = dose[win, 0]
            muF = (1 - c) * muF + c * np.sum(w * sf ** 2) / max(np.sum(w * sf), 1e-12)
            muCR = (1 - c) * muCR + c * np.sum(w * depth[win])
        # (not retained) adaptive composition: probability matching on a per-use credit
        rate = np.array([win[op == k].mean() if (op == k).any() else 0.0 for k in range(K)])
        if credit == "gain":      # mean improvement per use of the toxin (magnitude, not frequency)
            rate = np.array([gain[op == k].mean() if (op == k).any() else 0.0 for k in range(K)])
        if rate.sum() > 0 and adapt_mix:
            target = np.where(allowed, pmin + (1 - Ka * pmin) * rate / rate.sum(), 0.0)
            prob = 0.8 * prob + 0.2 * target
            prob = prob / prob.sum()
        acc = FU <= F
        X[acc], F[acc] = U[acc], FU[acc]
        if log is not None:
            log.append((ev.tau, prob.copy(), muF, muCR))


NEW = {"CSNO": CSNO}
