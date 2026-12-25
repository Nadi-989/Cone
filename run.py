"""Main experiments. Usage: python3 run.py <classical|cec|eng> [nproc]
Environment: CSNO_RUNS (default 30); CSNO_ONLY="A,B" runs only these algorithms and merges into an existing result file."""
import sys, os, time, pickle, warnings
import numpy as np
from multiprocessing import Pool
warnings.filterwarnings("ignore")
import bench
from core import Ev
from baselines import BASELINES
from newalgos import NEW

ALGOS = {**NEW, **BASELINES}
RUNS = int(os.environ.get("CSNO_RUNS", 30))   # 30 in the paper; lower it only for a quick test
# fixed per-algorithm seed offsets (kept from the original study so that every run is reproducible)
SEED_INDEX = {"CSNO": 0, "PSO": 6, "DE": 7, "GWO": 8, "WOA": 9, "SCA": 10, "HHO": 11, "SHADE": 12}
SUITES = {"classical": (lambda: bench.classical(30), 15000),
          "cec": (lambda: bench.cec2017(10), 100000),
          "eng": (bench.engineering, 15000)}
_P = {}


def job(args):
    suite, pi, an = args
    if suite not in _P:
        _P[suite] = SUITES[suite][0]()
    p = _P[suite][pi]; budget = SUITES[suite][1]
    ai = SEED_INDEX[an]
    finals = np.empty(RUNS); curves = np.empty((RUNS, 50)); xs = []
    t0 = time.time()
    for r in range(RUNS):
        seed = 100000 * (ai + 1) + 1000 * (pi + 1) + r
        bench.NOISE_RNG = np.random.default_rng(seed + 7)
        ev = Ev(p, budget)
        ALGOS[an](ev, np.random.default_rng(seed))
        assert ev.fes <= budget
        finals[r] = ev.best; curves[r] = ev.curve; xs.append(ev.xbest)
    return (p.name, an, finals, curves, np.array(xs), (time.time() - t0) / RUNS)


if __name__ == "__main__":
    suite = sys.argv[1]; nproc = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    probs = SUITES[suite][0]()
    only = [a for a in os.environ.get("CSNO_ONLY", "").split(",") if a]
    tasks = [(suite, pi, an) for pi in range(len(probs)) for an in ALGOS if (not only or an in only)]
    out = f"res_{suite}.pkl"
    res = pickle.load(open(out, "rb"))["res"] if (only and os.path.exists(out)) else {}
    meta = dict(suite=suite, budget=SUITES[suite][1], runs=RUNS, algos=list(ALGOS),
                problems=[(p.name, p.dim, p.fopt, p.group) for p in probs])
    t0 = time.time()
    with Pool(nproc) as pool:
        for k, (pn, an, f, c, x, t) in enumerate(pool.imap_unordered(job, tasks)):
            res[(pn, an)] = dict(finals=f, curves=c, xs=x, time=t)
            if k % 24 == 0:
                print(f"{k+1}/{len(tasks)} {time.time()-t0:.0f}s", flush=True)
                pickle.dump(dict(meta=meta, res=res), open(out, "wb"))
    pickle.dump(dict(meta=meta, res=res), open(out, "wb"))
    print("DONE", suite, f"{time.time()-t0:.0f}s", flush=True)
