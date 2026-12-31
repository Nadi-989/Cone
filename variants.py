"""Named variants of CSNO for the ablation, sensitivity and population-size studies
(module-level so that they can be pickled by multiprocessing)."""
from functools import partial
from newalgos import CSNO
from baselines import BASELINES, SHADE, LSHADE

ABL = {
 "CSNO": CSNO,                                                    # full method (taken from the main experiment)
 "no-harpoon": partial(CSNO, ops=(1, 3)),
 "no-net": partial(CSNO, ops=(0, 3)),
 "no-lure": partial(CSNO, ops=(0, 1)),
 "fixed-dose": partial(CSNO, adapt_dose=False),
 "plus-defence": partial(CSNO, ops=(0, 1, 2, 3)),                 # fourth (defensive) toxin added
 "adaptive-count": partial(CSNO, adapt_mix=True, credit="count"),  # adaptive mixture, success-rate credit
 "adaptive-gain": partial(CSNO, adapt_mix=True, credit="gain"),    # adaptive mixture, improvement credit
 "first-version": partial(CSNO, ops=(0, 1, 2, 3), adapt_mix=True, credit="count"),
}
SENS = {
 "default": CSNO,
 "N=20": partial(CSNO, n=20), "N=50": partial(CSNO, n=50), "N=100": partial(CSNO, n=100),
 "elite=0.1": partial(CSNO, top=0.1), "elite=0.4": partial(CSNO, top=0.4),
 "c=0.05": partial(CSNO, c=0.05), "c=0.30": partial(CSNO, c=0.30),
}
D30 = {"CSNO": CSNO, **BASELINES}
N100 = {"CSNO-100": partial(CSNO, n=100), "SHADE-100": partial(SHADE, n=100)}
SUBSET = ["C1", "C3", "C5", "C7", "C10", "C12", "C15", "C18", "C21", "C24", "C27", "C30"]
# key: (algorithms, dimension, budget, subset of functions or None)
SETS = {"abl": (ABL, 10, 100000, None), "sens": (SENS, 10, 100000, SUBSET), "d30": (D30, 30, 300000, None),
        "n100": (N100, 10, 100000, None), "n100d30": (N100, 30, 300000, None),
        "lshade": ({"L-SHADE": LSHADE}, 10, 100000, None), "lshaded30": ({"L-SHADE": LSHADE}, 30, 300000, None)}
