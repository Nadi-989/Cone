"""Extra experiments for CSNO. Usage: python3 run2.py <abl|sens|d30|n100|n100d30|lshade|lshaded30> [nproc]
Environment: CSNO_RUNS (default 30); CSNO_ONLY="A,B" runs only these algorithms and merges into an existing result file."""
import sys, os, time, pickle, warnings
import numpy as np
from multiprocessing import Pool
warnings.filterwarnings("ignore")
import bench
from core import Ev
from variants import SETS
RUNS = int(os.environ.get("CSNO_RUNS", 30))   # 30 in the paper; lower it only for a quick test
OFFSET = {"abl": 1_000_000, "sens": 7_000_000, "d30": 30_000_000, "n100": 50_000_000, "n100d30": 60_000_000, "lshade": 80_000_000, "lshaded30": 90_000_000}
_P = {}


def job(args):
    key, pi, an = args
    algos, dim, budget, subset = SETS[key]
    if dim not in _P:
        _P[dim] = bench.cec2017(dim)
    p = _P[dim][pi]
    ai = list(algos).index(an)
    finals = np.empty(RUNS); curves = np.empty((RUNS, 50)); t0 = time.time()
    for r in range(RUNS):
        seed = OFFSET[key] + 100000 * (ai + 1) + 1000 * (pi + 1) + r
        ev = Ev(p, budget)
        algos[an](ev, np.random.default_rng(seed))
        finals[r] = ev.best; curves[r] = ev.curve
    return (p.name, an, finals, curves, (time.time() - t0) / RUNS)


if __name__ == "__main__":
    key = sys.argv[1]; nproc = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    algos, dim, budget, subset = SETS[key]
    probs = bench.cec2017(dim)
    idx = [i for i, p in enumerate(probs) if subset is None or p.name in subset]
    skip = {"abl": "CSNO", "sens": "default"}.get(key)   # the full default method is taken from the main experiment
    only = [a for a in os.environ.get("CSNO_ONLY", "").split(",") if a]
    names = [a for a in algos if a != skip and (not only or a in only)]
    out = f"res_{key}.pkl"
    resume = os.environ.get("CSNO_RESUME") == "1"        # keep finished (function, algorithm) pairs of an interrupted run
    res = pickle.load(open(out, "rb"))["res"] if ((only or resume) and os.path.exists(out)) else {}
    done = {k for k, v in res.items() if len(v["finals"]) == RUNS} if resume else set()
    tasks = [(key, i, an) for i in idx for an in names if (probs[i].name, an) not in done]
    meta = dict(key=key, dim=dim, budget=budget, runs=RUNS, algos=list(algos), problems=[(probs[i].name, probs[i].fopt) for i in idx])
    t0 = time.time()
    with Pool(nproc) as pool:
        for k, (pn, an, f, c, t) in enumerate(pool.imap_unordered(job, tasks)):
            res[(pn, an)] = dict(finals=f, curves=c, time=t)
            if k % 20 == 0:
                print(f"{k+1}/{len(tasks)} {time.time()-t0:.0f}s", flush=True)
                pickle.dump(dict(meta=meta, res=res), open(out, "wb"))
    pickle.dump(dict(meta=meta, res=res), open(out, "wb"))
    print("DONE", key, f"{time.time()-t0:.0f}s", flush=True)
