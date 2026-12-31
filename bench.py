"""Benchmark problems: 23 classical functions, CEC2017 (cec2017-py), 3 engineering designs.
Every problem exposes: name, dim, lb, ub (arrays), fopt (known optimum or None), f(X) for X of shape (n, dim).
"""
import warnings
import numpy as np

warnings.filterwarnings("ignore")


class Problem:
    def __init__(self, name, dim, lb, ub, func, fopt=None, group=""):
        self.name = name
        self.dim = dim
        self.lb = np.full(dim, lb, float) if np.isscalar(lb) else np.asarray(lb, float)
        self.ub = np.full(dim, ub, float) if np.isscalar(ub) else np.asarray(ub, float)
        self.func = func
        self.fopt = fopt
        self.group = group

    def f(self, X):
        return self.func(X)


# ----------------------------------------------------------------------------- classical 23
def _u(x, a, k, m):
    return k * ((x - a) ** m) * (x > a) + k * ((-x - a) ** m) * (x < -a)


def f1(X): return np.sum(X ** 2, 1)
def f2(X): return np.sum(np.abs(X), 1) + np.prod(np.abs(X), 1)
def f3(X): return np.sum(np.cumsum(X, 1) ** 2, 1)
def f4(X): return np.max(np.abs(X), 1)
def f5(X): return np.sum(100 * (X[:, 1:] - X[:, :-1] ** 2) ** 2 + (X[:, :-1] - 1) ** 2, 1)
def f6(X): return np.sum(np.floor(X + 0.5) ** 2, 1)


def f7(X):
    # quartic with noise; noise drawn from a module-level generator seeded per run by the runner
    d = X.shape[1]
    return np.sum(np.arange(1, d + 1) * X ** 4, 1) + NOISE_RNG.random(X.shape[0])


def f8(X): return np.sum(-X * np.sin(np.sqrt(np.abs(X))), 1)
def f9(X): return np.sum(X ** 2 - 10 * np.cos(2 * np.pi * X) + 10, 1)


def f10(X):
    d = X.shape[1]
    return (-20 * np.exp(-0.2 * np.sqrt(np.sum(X ** 2, 1) / d))
            - np.exp(np.sum(np.cos(2 * np.pi * X), 1) / d) + 20 + np.e)


def f11(X):
    d = X.shape[1]
    return np.sum(X ** 2, 1) / 4000 - np.prod(np.cos(X / np.sqrt(np.arange(1, d + 1))), 1) + 1


def f12(X):
    d = X.shape[1]
    y = 1 + (X + 1) / 4
    return (np.pi / d) * (10 * np.sin(np.pi * y[:, 0]) ** 2
                          + np.sum((y[:, :-1] - 1) ** 2 * (1 + 10 * np.sin(np.pi * y[:, 1:]) ** 2), 1)
                          + (y[:, -1] - 1) ** 2) + np.sum(_u(X, 10, 100, 4), 1)


def f13(X):
    return 0.1 * (np.sin(3 * np.pi * X[:, 0]) ** 2
                  + np.sum((X[:, :-1] - 1) ** 2 * (1 + np.sin(3 * np.pi * X[:, 1:]) ** 2), 1)
                  + (X[:, -1] - 1) ** 2 * (1 + np.sin(2 * np.pi * X[:, -1]) ** 2)) + np.sum(_u(X, 5, 100, 4), 1)


_A14 = np.array([[-32, -16, 0, 16, 32] * 5,
                 [-32] * 5 + [-16] * 5 + [0] * 5 + [16] * 5 + [32] * 5], float)


def f14(X):
    s = np.sum((X[:, :, None] - _A14[None, :, :]) ** 6, 1)  # (n,25)
    return 1.0 / (1 / 500 + np.sum(1.0 / (np.arange(1, 26) + s), 1))


_a15 = np.array([.1957, .1947, .1735, .16, .0844, .0627, .0456, .0342, .0323, .0235, .0246])
_b15 = 1 / np.array([.25, .5, 1, 2, 4, 6, 8, 10, 12, 14, 16])


def f15(X):
    x1, x2, x3, x4 = [X[:, [i]] for i in range(4)]
    return np.sum((_a15 - x1 * (_b15 ** 2 + _b15 * x2) / (_b15 ** 2 + _b15 * x3 + x4)) ** 2, 1)


def f16(X):
    x, y = X[:, 0], X[:, 1]
    return 4 * x ** 2 - 2.1 * x ** 4 + x ** 6 / 3 + x * y - 4 * y ** 2 + 4 * y ** 4


def f17(X):
    x, y = X[:, 0], X[:, 1]
    return (y - 5.1 / (4 * np.pi ** 2) * x ** 2 + 5 / np.pi * x - 6) ** 2 + 10 * (1 - 1 / (8 * np.pi)) * np.cos(x) + 10


def f18(X):
    x, y = X[:, 0], X[:, 1]
    return ((1 + (x + y + 1) ** 2 * (19 - 14 * x + 3 * x ** 2 - 14 * y + 6 * x * y + 3 * y ** 2))
            * (30 + (2 * x - 3 * y) ** 2 * (18 - 32 * x + 12 * x ** 2 + 48 * y - 36 * x * y + 27 * y ** 2)))


_a19 = np.array([[3, 10, 30], [.1, 10, 35], [3, 10, 30], [.1, 10, 35]])
_c19 = np.array([1, 1.2, 3, 3.2])
_p19 = np.array([[.3689, .117, .2673], [.4699, .4387, .747], [.1091, .8732, .5547], [.03815, .5743, .8828]])


def f19(X):
    return -np.sum(_c19 * np.exp(-np.sum(_a19[None] * (X[:, None, :] - _p19[None]) ** 2, 2)), 1)


_a20 = np.array([[10, 3, 17, 3.5, 1.7, 8], [.05, 10, 17, .1, 8, 14], [3, 3.5, 1.7, 10, 17, 8], [17, 8, .05, 10, .1, 14]])
_p20 = np.array([[.1312, .1696, .5569, .0124, .8283, .5886], [.2329, .4135, .8307, .3736, .1004, .9991],
                 [.2348, .1415, .3522, .2883, .3047, .6650], [.4047, .8828, .8732, .5743, .1091, .0381]])


def f20(X):
    return -np.sum(_c19 * np.exp(-np.sum(_a20[None] * (X[:, None, :] - _p20[None]) ** 2, 2)), 1)


_ash = np.array([[4, 4, 4, 4], [1, 1, 1, 1], [8, 8, 8, 8], [6, 6, 6, 6], [3, 7, 3, 7],
                 [2, 9, 2, 9], [5, 5, 3, 3], [8, 1, 8, 1], [6, 2, 6, 2], [7, 3.6, 7, 3.6]])
_csh = np.array([.1, .2, .2, .4, .4, .6, .3, .7, .5, .5])


def _shekel(m):
    def f(X):
        return -np.sum(1.0 / (np.sum((X[:, None, :] - _ash[None, :m]) ** 2, 2) + _csh[:m]), 1)
    return f


NOISE_RNG = np.random.default_rng(0)


def classical(dim=30):
    P = []
    spec = [("F1", f1, -100, 100, 0.0), ("F2", f2, -10, 10, 0.0), ("F3", f3, -100, 100, 0.0),
            ("F4", f4, -100, 100, 0.0), ("F5", f5, -30, 30, 0.0), ("F6", f6, -100, 100, 0.0),
            ("F7", f7, -1.28, 1.28, 0.0), ("F8", f8, -500, 500, -418.9829 * dim), ("F9", f9, -5.12, 5.12, 0.0),
            ("F10", f10, -32, 32, 0.0), ("F11", f11, -600, 600, 0.0), ("F12", f12, -50, 50, 0.0),
            ("F13", f13, -50, 50, 0.0)]
    for n, f, lb, ub, fo in spec:
        P.append(Problem(n, dim, lb, ub, f, fo, "unimodal" if int(n[1:]) <= 7 else "multimodal"))
    P.append(Problem("F14", 2, -65.536, 65.536, f14, 0.998004, "fixed"))
    P.append(Problem("F15", 4, -5, 5, f15, 0.00030749, "fixed"))
    P.append(Problem("F16", 2, -5, 5, f16, -1.0316285, "fixed"))
    P.append(Problem("F17", 2, [-5, 0], [10, 15], f17, 0.397887, "fixed"))
    P.append(Problem("F18", 2, -2, 2, f18, 3.0, "fixed"))
    P.append(Problem("F19", 3, 0, 1, f19, -3.86278, "fixed"))
    P.append(Problem("F20", 6, 0, 1, f20, -3.32237, "fixed"))
    P.append(Problem("F21", 4, 0, 10, _shekel(5), -10.1532, "fixed"))
    P.append(Problem("F22", 4, 0, 10, _shekel(7), -10.4029, "fixed"))
    P.append(Problem("F23", 4, 0, 10, _shekel(10), -10.5364, "fixed"))
    return P


# ----------------------------------------------------------------------------- CEC2017
def cec2017(dim=10):
    """CEC2017 single-objective suite (cec2017-py by D. Tilley). F2 is excluded, as is customary,
    because it was withdrawn from the official suite for numerical instability."""
    import cec2017.functions as C
    P = []
    for k in range(1, 31):
        if k == 2:
            continue
        fn = C.all_functions[k - 1]
        P.append(Problem(f"C{k}", dim, -100, 100, fn, 100.0 * k, "cec2017"))
    return P


# ----------------------------------------------------------------------------- engineering (static penalty)
PEN = 1e6


def _pen(G):
    return PEN * np.sum(np.maximum(0.0, G) ** 2, 0) + 1e3 * np.sum(G > 0, 0)


def spring_raw(X):
    d, D, N = X[:, 0], X[:, 1], X[:, 2]
    cost = (N + 2) * D * d ** 2
    G = np.array([1 - D ** 3 * N / (71785 * d ** 4),
                  (4 * D ** 2 - d * D) / (12566 * (D * d ** 3 - d ** 4)) + 1 / (5108 * d ** 2) - 1,
                  1 - 140.45 * d / (D ** 2 * N),
                  (d + D) / 1.5 - 1])
    return cost, G


def vessel_raw(X):
    Ts = np.round(X[:, 0] / 0.0625) * 0.0625
    Th = np.round(X[:, 1] / 0.0625) * 0.0625
    R, L = X[:, 2], X[:, 3]
    cost = 0.6224 * Ts * R * L + 1.7781 * Th * R ** 2 + 3.1661 * Ts ** 2 * L + 19.84 * Ts ** 2 * R
    G = np.array([-Ts + 0.0193 * R, -Th + 0.00954 * R,
                  -np.pi * R ** 2 * L - 4 / 3 * np.pi * R ** 3 + 1296000, L - 240])
    return cost, G


def beam_raw(X):
    h, l, t, b = X[:, 0], X[:, 1], X[:, 2], X[:, 3]
    P, L, E, Gm, tmax, smax, dmax = 6000, 14, 30e6, 12e6, 13600, 30000, 0.25
    cost = 1.10471 * h ** 2 * l + 0.04811 * t * b * (14 + l)
    M = P * (L + l / 2)
    R = np.sqrt(l ** 2 / 4 + ((h + t) / 2) ** 2)
    J = 2 * (np.sqrt(2) * h * l * (l ** 2 / 12 + ((h + t) / 2) ** 2))
    t1 = P / (np.sqrt(2) * h * l)
    t2 = M * R / J
    tau = np.sqrt(t1 ** 2 + 2 * t1 * t2 * l / (2 * R) + t2 ** 2)
    sigma = 6 * P * L / (b * t ** 2)
    delta = 4 * P * L ** 3 / (E * t ** 3 * b)
    Pc = 4.013 * E * np.sqrt(t ** 2 * b ** 6 / 36) / L ** 2 * (1 - t / (2 * L) * np.sqrt(E / (4 * Gm)))
    G = np.array([tau - tmax, sigma - smax, h - b, 0.10471 * h ** 2 + 0.04811 * t * b * (14 + l) - 5,
                  0.125 - h, delta - dmax, P - Pc])
    return cost, G


def _wrap(raw):
    def f(X):
        c, G = raw(X)
        v = c + _pen(G)
        return np.where(np.isfinite(v), v, 1e30)
    return f


def engineering():
    return [Problem("Spring", 3, [0.05, 0.25, 2.0], [2.0, 1.3, 15.0], _wrap(spring_raw), None, "eng"),
            Problem("Vessel", 4, [0.0625, 0.0625, 10, 10], [6.1875, 6.1875, 200, 200], _wrap(vessel_raw), None, "eng"),
            Problem("Beam", 4, [0.1, 0.1, 0.1, 0.1], [2, 10, 10, 2], _wrap(beam_raw), None, "eng")]


RAW = {"Spring": spring_raw, "Vessel": vessel_raw, "Beam": beam_raw}
