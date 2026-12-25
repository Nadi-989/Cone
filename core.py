"""Evaluation-budget bookkeeping shared by every algorithm."""
import math
import numpy as np


class Ev:
    """Counts function evaluations, enforces the budget, tracks best-so-far and a convergence curve."""

    def __init__(self, prob, max_fes, n_points=50):
        self.p = prob
        self.max_fes = max_fes
        self.fes = 0
        self.best = np.inf
        self.xbest = None
        self.step = max_fes // n_points
        self.curve = np.full(n_points, np.nan)

    @property
    def done(self):
        return self.fes >= self.max_fes

    @property
    def tau(self):
        return min(1.0, self.fes / self.max_fes)

    def __call__(self, X):
        X = np.atleast_2d(X)
        n = X.shape[0]
        out = np.full(n, np.inf)
        room = self.max_fes - self.fes
        if room <= 0:
            return out
        m = min(n, room)
        v = np.asarray(self.p.f(X[:m]), float)
        v = np.where(np.isfinite(v), v, 1e300)
        out[:m] = v
        # record curve checkpoints crossed by this batch
        run = np.minimum.accumulate(np.minimum(v, self.best))
        for k in range(self.fes // self.step, (self.fes + m) // self.step):
            idx = (k + 1) * self.step - self.fes - 1
            if k < len(self.curve):
                self.curve[k] = run[idx]
        j = int(np.argmin(v))
        if v[j] < self.best:
            self.best = float(v[j])
            self.xbest = X[j].copy()
        self.fes += m
        return out


def init_pop(ev, n, rng):
    p = ev.p
    X = p.lb + rng.random((n, p.dim)) * (p.ub - p.lb)
    return X, ev(X)


def clip(X, p):
    return np.clip(X, p.lb, p.ub)


def levy(rng, shape, beta=1.5):
    s = (math.gamma(1 + beta) * math.sin(math.pi * beta / 2)
         / (math.gamma((1 + beta) / 2) * beta * 2 ** ((beta - 1) / 2))) ** (1 / beta)
    u = rng.normal(0, s, shape)
    v = rng.normal(0, 1, shape)
    return u / np.abs(v) ** (1 / beta)
