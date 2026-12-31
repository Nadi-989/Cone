"""Cone Snail Optimizer (CSNO) - standalone implementation (NumPy only).

    best_x, best_f, history = csno(f, lb, ub, dim=10, n=30, max_fes=100000, seed=0)

f takes a 1-D array and returns a scalar to be minimised.
"""
import numpy as np


def csno(f, lb, ub, dim=None, n=30, max_fes=100000, seed=None, c=0.1, elite=0.2):
    rng = np.random.default_rng(seed)
    lb = np.atleast_1d(np.asarray(lb, float)); ub = np.atleast_1d(np.asarray(ub, float))
    d = int(dim) if dim is not None else max(lb.size, ub.size)
    lb = np.broadcast_to(lb, (d,)).copy(); ub = np.broadcast_to(ub, (d,)).copy()
    evaluate = lambda P: np.array([f(x) for x in P], float)

    X = lb + rng.random((n, d)) * (ub - lb)                      # Eq. (1)
    F = evaluate(X); fes = n
    mu_f, mu_cr = 0.5, 0.5
    n_elite = max(2, int(round(elite * n)))
    history = [F.min()]

    def others(k):                                                # random indices different from i
        out = []
        for _ in range(k):
            r = rng.integers(0, n - 1, n)
            out.append(r + (r >= np.arange(n)))
        return out

    while fes < max_fes:
        tau = fes / max_fes
        order = np.argsort(F)
        E = X[order[:n_elite]]; centroid = E.mean(0)
        op = rng.integers(0, 3, n)                                # one of three toxins, equal probability
        dose = np.clip(mu_f + 0.1 * rng.standard_cauchy(n), 0.05, 1.0)[:, None]      # Eq. (2)
        depth = np.clip(rng.normal(mu_cr, 0.1, n), 0.0, 1.0)
        r1, r2, r3 = others(3)
        prey = E[rng.integers(0, n_elite, n)]
        V1 = X + dose * (prey - X) + dose * (X[r1] - X[r2])                           # harpoon, Eq. (3)
        V2 = centroid + (1 - tau) * rng.standard_normal((n, d)) * (X - centroid) + tau * dose * (X[r1] - X[r2])   # net, Eq. (4)
        V3 = X[r1] + dose * (X[r2] - X[r3])                                           # lure, Eq. (5)
        V = np.where((op == 0)[:, None], V1, np.where((op == 1)[:, None], V2, V3))
        mask = rng.random((n, d)) < depth[:, None]                                    # Eq. (6)
        mask[np.arange(n), rng.integers(0, d, n)] = True
        U = np.where(mask, V, X)
        U = np.where(U < lb, (lb + X) / 2, U); U = np.where(U > ub, (ub + X) / 2, U)  # bound repair
        if fes + n > max_fes:
            U = U[: max_fes - fes]
        m = len(U)
        FU = evaluate(U); fes += m
        win = FU < F[:m]
        if win.any():                                                                 # Eq. (8)
            gain = (F[:m] - FU)[win]
            w = gain / gain.sum() if gain.sum() > 0 else np.full(gain.size, 1.0 / gain.size)
            sf = dose[:m][win, 0]
            mu_f = (1 - c) * mu_f + c * np.sum(w * sf ** 2) / max(np.sum(w * sf), 1e-12)
            mu_cr = (1 - c) * mu_cr + c * np.sum(w * depth[:m][win])
        acc = FU <= F[:m]                                                             # Eq. (7)
        idx = np.where(acc)[0]
        X[idx] = U[idx]; F[idx] = FU[idx]
        history.append(F.min())
    b = int(np.argmin(F))
    return X[b].copy(), float(F[b]), np.array(history)


def _welded_beam(x):
    h, l, t, b = x
    P, L, E, G = 6000.0, 14.0, 30e6, 12e6
    tmax, smax, dmax = 13600.0, 30000.0, 0.25
    cost = 1.10471 * h ** 2 * l + 0.04811 * t * b * (14.0 + l)
    M = P * (L + l / 2); R = np.sqrt(l ** 2 / 4 + ((h + t) / 2) ** 2)
    J = 2 * (np.sqrt(2) * h * l * (l ** 2 / 12 + ((h + t) / 2) ** 2))
    t1 = P / (np.sqrt(2) * h * l); t2 = M * R / J
    tau = np.sqrt(t1 ** 2 + 2 * t1 * t2 * l / (2 * R) + t2 ** 2)
    sigma = 6 * P * L / (b * t ** 2); delta = 4 * P * L ** 3 / (E * t ** 3 * b)
    Pc = 4.013 * E * np.sqrt(t ** 2 * b ** 6 / 36) / L ** 2 * (1 - t / (2 * L) * np.sqrt(E / (4 * G)))
    g = np.array([tau - tmax, sigma - smax, h - b, 0.10471 * h ** 2 + 0.04811 * t * b * (14 + l) - 5, 0.125 - h, delta - dmax, P - Pc])
    v = np.maximum(0, g)
    return cost + 1e6 * np.sum(v ** 2) + 1e3 * np.sum(g > 0)


if __name__ == "__main__":
    shift = np.random.default_rng(1).uniform(-3, 3, 10)
    rastrigin = lambda x: float(np.sum((x - shift) ** 2 - 10 * np.cos(2 * np.pi * (x - shift)) + 10))
    x, fx, h = csno(rastrigin, -5.12, 5.12, dim=10, max_fes=100000, seed=0)
    print(f"Shifted Rastrigin, D = 10: best f = {fx:.3e}")
    x, fx, h = csno(_welded_beam, [0.1, 0.1, 0.1, 0.1], [2, 10, 10, 2], max_fes=15000, seed=0)
    print(f"Welded beam: cost = {fx:.6f}, x = {np.round(x, 6)}")
