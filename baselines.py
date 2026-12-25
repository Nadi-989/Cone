"""Reference algorithms with their standard published settings. Signature: algo(ev, rng, n=30)."""
import numpy as np
from core import init_pop, clip, levy


def PSO(ev, rng, n=30, w=0.7298, c1=1.49618, c2=1.49618):
    """Global-best PSO with the constriction-equivalent coefficients of Clerc and Kennedy (2002).
    Velocity is limited to 20% of the range; a particle stopped by a wall has that velocity component reversed."""
    p = ev.p
    X, F = init_pop(ev, n, rng)
    vmax = 0.2 * (p.ub - p.lb)
    V = rng.uniform(-1, 1, X.shape) * vmax
    P, PF = X.copy(), F.copy()
    g = P[np.argmin(PF)].copy()
    while not ev.done:
        V = w * V + c1 * rng.random(X.shape) * (P - X) + c2 * rng.random(X.shape) * (g - X)
        V = np.clip(V, -vmax, vmax)
        Xn = X + V
        out = (Xn < p.lb) | (Xn > p.ub)
        V = np.where(out, -0.5 * V, V)
        X = clip(Xn, p)
        F = ev(X)
        m = F < PF
        P[m], PF[m] = X[m], F[m]
        g = P[np.argmin(PF)].copy()


def DE(ev, rng, n=30, Fm=0.5, CR=0.9):
    """DE/rand/1/bin."""
    p = ev.p
    X, F = init_pop(ev, n, rng)
    d = p.dim
    while not ev.done:
        R = rng.random((n, n)); R[np.arange(n), np.arange(n)] = np.inf
        idx = np.argsort(R, 1)[:, :3]                      # three mutually distinct indices, all != i
        V = X[idx[:, 0]] + Fm * (X[idx[:, 1]] - X[idx[:, 2]])
        mask = rng.random((n, d)) < CR
        mask[np.arange(n), rng.integers(0, d, n)] = True
        U = clip(np.where(mask, V, X), p)
        FU = ev(U)
        m = FU <= F
        X[m], F[m] = U[m], FU[m]


def GWO(ev, rng, n=30):
    p = ev.p
    X, F = init_pop(ev, n, rng)
    while not ev.done:
        o = np.argsort(F)
        A_, B_, D_ = X[o[0]].copy(), X[o[1]].copy(), X[o[2]].copy()
        a = 2 - 2 * ev.tau
        Xn = np.zeros_like(X)
        for L in (A_, B_, D_):
            A = 2 * a * rng.random(X.shape) - a
            C = 2 * rng.random(X.shape)
            Xn += L - A * np.abs(C * L - X)
        X = clip(Xn / 3, p)
        F = ev(X)


def WOA(ev, rng, n=30):
    p = ev.p
    X, F = init_pop(ev, n, rng)
    b = int(np.argmin(F)); best, fb = X[b].copy(), F[b]
    while not ev.done:
        a = 2 - 2 * ev.tau
        a2 = -1 - ev.tau
        A = (2 * a * rng.random(n) - a)[:, None]
        C = 2 * rng.random((n, 1))
        l = ((a2 - 1) * rng.random(n) + 1)[:, None]
        pr = rng.random(n)[:, None]
        Xr = X[rng.integers(0, n, n)]
        explore = Xr - A * np.abs(C * Xr - X)
        encircle = best - A * np.abs(C * best - X)
        spiral = np.abs(best - X) * np.exp(l) * np.cos(2 * np.pi * l) + best
        Xn = np.where(pr < 0.5, np.where(np.abs(A) >= 1, explore, encircle), spiral)
        X = clip(Xn, p)
        F = ev(X)
        b = int(np.argmin(F))
        if F[b] < fb:
            best, fb = X[b].copy(), F[b]


def SCA(ev, rng, n=30):
    p = ev.p
    X, F = init_pop(ev, n, rng)
    b = int(np.argmin(F)); best, fb = X[b].copy(), F[b]
    while not ev.done:
        r1 = 2 - 2 * ev.tau
        r2 = 2 * np.pi * rng.random(X.shape)
        r3 = 2 * rng.random(X.shape)
        r4 = rng.random(X.shape)
        X = clip(np.where(r4 < 0.5, X + r1 * np.sin(r2) * np.abs(r3 * best - X),
                          X + r1 * np.cos(r2) * np.abs(r3 * best - X)), p)
        F = ev(X)
        b = int(np.argmin(F))
        if F[b] < fb:
            best, fb = X[b].copy(), F[b]


def HHO(ev, rng, n=30):
    """Harris hawks optimization, following the structure of the authors' reference code: all hawks are
    evaluated at the start of an iteration, then moved; rapid dives evaluate Y and, if needed, Z."""
    p = ev.p
    d = p.dim
    X = p.lb + rng.random((n, d)) * (p.ub - p.lb)
    rab, fr = None, np.inf
    while not ev.done:
        X = clip(X, p)
        F = ev(X)
        b = int(np.argmin(F))
        if F[b] < fr:
            rab, fr = X[b].copy(), F[b]
        if ev.done:
            break
        E = (2 * (1 - ev.tau) * (2 * rng.random(n) - 1))[:, None]
        absE = np.abs(E)
        q = rng.random((n, 1)); r = rng.random((n, 1))
        J = 2 * (1 - rng.random((n, 1)))
        mean = X.mean(0)
        Xr = X[rng.integers(0, n, n)]
        perch1 = Xr - rng.random((n, 1)) * np.abs(Xr - 2 * rng.random((n, 1)) * X)
        perch2 = (rab - mean) - rng.random((n, 1)) * (p.lb + rng.random((n, 1)) * (p.ub - p.lb))
        explore = np.where(q < 0.5, perch1, perch2)
        soft = (rab - X) - E * np.abs(J * rab - X)
        hard = rab - E * np.abs(rab - X)
        Xn = np.where(absE >= 1, explore, np.where(absE >= 0.5, soft, hard))
        dive = ((absE < 1) & (r < 0.5))[:, 0]
        if dive.any():
            idx = np.where(dive)[0]
            base = np.where(absE[idx] >= 0.5, X[idx], mean)
            Y = clip(rab - E[idx] * np.abs(J[idx] * rab - base), p)
            fy = ev(Y)
            Z = clip(Y + rng.random((len(idx), d)) * levy(rng, (len(idx), d)), p)
            need = fy >= F[idx]
            fz = np.full(len(idx), np.inf)
            if need.any():
                fz[need] = ev(Z[need])
            new = np.where((fy < F[idx])[:, None], Y, np.where((fz < F[idx])[:, None], Z, X[idx]))
            Xn[idx] = new
        X = Xn


def SHADE(ev, rng, n=30, H=10, pbest=0.11):
    """Success-history based adaptive DE (Tanabe and Fukunaga, 2013): current-to-pbest/1/bin with an
    external archive and historical memories of F and CR. Population size is fixed to n for parity."""
    p = ev.p; d = p.dim
    X, F = init_pop(ev, n, rng)
    MF = np.full(H, 0.5); MCR = np.full(H, 0.5); kpos = 0
    arch = np.empty((0, d))
    npb = max(2, int(round(pbest * n)))
    while not ev.done:
        ri = rng.integers(0, H, n)
        CR = np.clip(rng.normal(MCR[ri], 0.1), 0, 1)
        Fi = MF[ri] + 0.1 * rng.standard_cauchy(n)
        bad = Fi <= 0
        while bad.any():
            Fi[bad] = MF[ri[bad]] + 0.1 * rng.standard_cauchy(int(bad.sum()))
            bad = Fi <= 0
        Fi = np.minimum(Fi, 1.0)[:, None]
        order = np.argsort(F)
        xp = X[order[rng.integers(0, npb, n)]]
        r1 = rng.integers(0, n - 1, n); r1 = r1 + (r1 >= np.arange(n))
        pool = np.vstack([X, arch]) if len(arch) else X
        r2 = rng.integers(0, len(pool), n)
        clash = (r2 == np.arange(n)) | (r2 == r1)
        while clash.any():
            r2[clash] = rng.integers(0, len(pool), int(clash.sum()))
            clash = (r2 == np.arange(n)) | (r2 == r1)
        V = X + Fi * (xp - X) + Fi * (X[r1] - pool[r2])
        V = np.where(V < p.lb, (p.lb + X) / 2, V); V = np.where(V > p.ub, (p.ub + X) / 2, V)
        mask = rng.random((n, d)) < CR[:, None]
        mask[np.arange(n), rng.integers(0, d, n)] = True
        U = np.where(mask, V, X)
        FU = ev(U)
        win = FU < F
        if win.any():
            arch = np.vstack([arch, X[win]])
            if len(arch) > n:
                arch = arch[rng.permutation(len(arch))[:n]]
            df = F[win] - FU[win]
            wgt = df / df.sum() if df.sum() > 0 else np.full(win.sum(), 1 / win.sum())
            sf = Fi[win, 0]; scr = CR[win]
            MF[kpos] = np.sum(wgt * sf ** 2) / max(np.sum(wgt * sf), 1e-12)
            MCR[kpos] = np.sum(wgt * scr)
            kpos = (kpos + 1) % H
        acc = FU <= F
        X[acc], F[acc] = U[acc], FU[acc]


def LSHADE(ev, rng, n=None, H=6, pbest=0.11, arc_rate=2.6, nmin=4):
    """L-SHADE (Tanabe and Fukunaga, 2014) with its published settings: SHADE with linear population size
    reduction from 18 D to 4, memory size 6, p = 0.11, archive rate 2.6 and the terminal value for CR."""
    p = ev.p; d = p.dim
    n0 = 18 * d if n is None else n
    n = n0
    X, F = init_pop(ev, n, rng)
    MF = np.full(H, 0.5); MCR = np.full(H, 0.5); kpos = 0      # MCR = -1 stands for the terminal value
    arch = np.empty((0, d))
    while not ev.done:
        ri = rng.integers(0, H, n)
        CR = np.where(MCR[ri] < 0, 0.0, np.clip(rng.normal(np.maximum(MCR[ri], 0), 0.1), 0, 1))
        Fi = MF[ri] + 0.1 * rng.standard_cauchy(n)
        bad = Fi <= 0
        while bad.any():
            Fi[bad] = MF[ri[bad]] + 0.1 * rng.standard_cauchy(int(bad.sum()))
            bad = Fi <= 0
        Fi = np.minimum(Fi, 1.0)[:, None]
        order = np.argsort(F)
        npb = max(2, int(round(pbest * n)))
        xp = X[order[rng.integers(0, npb, n)]]
        r1 = rng.integers(0, n - 1, n); r1 = r1 + (r1 >= np.arange(n))
        pool = np.vstack([X, arch]) if len(arch) else X
        r2 = rng.integers(0, len(pool), n)
        clash = (r2 == np.arange(n)) | (r2 == r1)
        while clash.any():
            r2[clash] = rng.integers(0, len(pool), int(clash.sum()))
            clash = (r2 == np.arange(n)) | (r2 == r1)
        V = X + Fi * (xp - X) + Fi * (X[r1] - pool[r2])
        V = np.where(V < p.lb, (p.lb + X) / 2, V); V = np.where(V > p.ub, (p.ub + X) / 2, V)
        mask = rng.random((n, d)) < CR[:, None]
        mask[np.arange(n), rng.integers(0, d, n)] = True
        U = np.where(mask, V, X)
        FU = ev(U)
        win = FU < F
        if win.any():
            arch = np.vstack([arch, X[win]])
            df = F[win] - FU[win]
            wgt = df / df.sum() if df.sum() > 0 else np.full(win.sum(), 1 / win.sum())
            sf = Fi[win, 0]; scr = CR[win]
            MF[kpos] = np.sum(wgt * sf ** 2) / max(np.sum(wgt * sf), 1e-12)
            MCR[kpos] = -1.0 if (MCR[kpos] < 0 or scr.max() <= 0) else np.sum(wgt * scr ** 2) / max(np.sum(wgt * scr), 1e-12)
            kpos = (kpos + 1) % H
        acc = FU <= F
        X[acc], F[acc] = U[acc], FU[acc]
        nn = max(nmin, int(round(n0 + (nmin - n0) * ev.tau)))      # linear population size reduction
        if nn < n:
            keep = np.sort(np.argsort(F, kind="stable")[:nn]); X, F = X[keep], F[keep]; n = nn
        cap = int(round(arc_rate * n))
        if len(arch) > cap:
            arch = arch[rng.permutation(len(arch))[:cap]]


BASELINES = {"PSO": PSO, "DE": DE, "GWO": GWO, "WOA": WOA, "SCA": SCA, "HHO": HHO, "SHADE": SHADE}
