# Cone Snail Optimizer (CSNO)

Code, experiments and results for the Cone Snail Optimizer, a population-based metaheuristic for
continuous optimization with three "toxin" operators (harpoon, net, lure) and success-based adaptation of
the step size and crossover rate.

## Quick use

```python
from csno_pkg.csno import csno
best_x, best_f, history = csno(lambda x: (x ** 2).sum(), -100, 100, dim=10, max_fes=100000, seed=0)
```

`python3 csno_pkg/csno.py` runs two small demos. `csno_pkg/CSNO.m` is a MATLAB translation
(`demo_CSNO.m` runs it); it is a direct translation and should be checked in MATLAB before use.

## Reproducing the results

```bash
pip install -r requirements.txt
python3 run.py classical 4             # 23 classical functions          (last argument = number of processes)
python3 run.py eng 4                   # three engineering design problems
python3 run.py cec 4                   # CEC2017, D = 10
python3 run2.py abl 4                  # ablation study
python3 run2.py sens 4                 # parameter sensitivity
python3 run2.py n100 4                 # CSNO and SHADE with N = 100, D = 10
python3 run2.py d30 4                  # CEC2017, D = 30 (longest step)
python3 run2.py n100d30 4              # CSNO and SHADE with N = 100, D = 30
python3 run2.py lshade 4               # L-SHADE, D = 10
python3 run2.py lshaded30 4            # L-SHADE, D = 30
python3 make_tables.py                 # results_summary.csv, pvalues.csv, mean ranks and win/tie/loss counts
python3 make_figures.py                # the five figures in fig/
```

To redraw only the figures from the saved results, run `python3 make_figures.py`.

Every run is seeded, so the results are reproduced exactly. The environment variable `CSNO_RUNS`
(default 30) sets the number of runs per problem; use a small value for a quick test. With `CSNO_RESUME=1`,
`run2.py` continues an interrupted experiment instead of starting again.
`CSNO_kaggle.ipynb` runs the whole pipeline on Kaggle (turn Internet on, then "Save & Run All").

## Files

| File | Content |
|---|---|
| `newalgos.py` | CSNO, with switches for the components evaluated in the ablation study |
| `baselines.py` | PSO, DE, GWO, WOA, SCA, HHO, SHADE, L-SHADE |
| `bench.py`, `core.py` | benchmark problems, evaluation counter, shared helpers |
| `variants.py` | ablation, sensitivity and population-size configurations |
| `run.py`, `run2.py` | experiment drivers (results are stored in `res_*.pkl`) |
| `make_figures.py` | redraws the five figures in `fig/` from the saved results, without running any experiment |
| `fig/` | the five figures of the paper (17 cm wide, 600 dpi) |
| `analyze.py`, `make_tables.py` | statistics, rank tables and p-values from the saved results |
| `csno_pkg/` | standalone Python and MATLAB implementations |
| `ORIGINAL_REFERENCES.txt` | primary (pre-2020) sources of the methods and benchmarks |
| `pvalues.csv` | p-values of all Wilcoxon tests and effect sizes A in full precision |
| `results_summary.csv` | mean, median, standard deviation, best value and rank for every function and algorithm |
| `supplement/` | Tables S1 to S8: detailed results (Word file) |
