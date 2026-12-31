"""Statistics, tables (Markdown) and figures for one proposed algorithm versus the reference set."""
import pickle
import numpy as np
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import ticker as mt
import bench

REF = ["PSO", "DE", "GWO", "WOA", "SCA", "HHO", "SHADE"]
ZERO = 1e-8


def load():
    D = {}
    for s in ("classical", "cec", "eng"):
        D[s] = pickle.load(open(f"res_{s}.pkl", "rb"))
    return D


def fmt(v):
    if v == 0:
        return "0.00E+00"
    return f"{v:.2E}"


def _fopt(D, suite, pname):
    return dict((p[0], p[2]) for p in D[suite]["meta"]["problems"])[pname]


def values(D, suite, pname, alg):
    f = D[suite]["res"][(pname, alg)]["finals"].copy()
    if suite not in ("classical", "eng"):
        f = f - _fopt(D, suite, pname)
        f[f < ZERO] = 0.0
    return f


def curve(D, suite, pname, alg):
    c = D[suite]["res"][(pname, alg)]["curves"].mean(0)
    if suite not in ("classical", "eng"):
        c = np.maximum(c - _fopt(D, suite, pname), ZERO)
    return c


def suite_stats(D, suite, new, REF=REF):
    """Per-function mean/median/std/rank, Wilcoxon outcomes and Friedman test for [new] + REF."""
    algs = [new] + list(REF)
    names = [p[0] for p in D[suite]["meta"]["problems"]]
    mean = np.array([[values(D, suite, n, a).mean() for a in algs] for n in names])
    std = np.array([[values(D, suite, n, a).std(ddof=1) for a in algs] for n in names])
    best = np.array([[values(D, suite, n, a).min() for a in algs] for n in names])
    median = np.array([[np.median(values(D, suite, n, a)) for a in algs] for n in names])
    key = np.array([[float(f"{m:.2E}") for m in row] for row in mean])     # ties are decided at the printed precision
    ranks = np.array([stats.rankdata(r, method="average") for r in key])
    mkey = np.array([[float(f"{m:.2E}") for m in row] for row in median])
    mranks = np.array([stats.rankdata(r, method="average") for r in mkey])
    wil = {}
    for a in algs[1:]:
        out = []
        for n in names:
            x, y = values(D, suite, n, new), values(D, suite, n, a)
            if np.allclose(x, y) or (x.std() == 0 and y.std() == 0 and x[0] == y[0]):
                out.append((1.0, "="))
                continue
            pv = stats.mannwhitneyu(x, y, alternative="two-sided").pvalue
            if pv >= 0.05:
                out.append((pv, "="))
            else:
                # direction: which sample tends to be smaller (better)
                u_less = stats.mannwhitneyu(x, y, alternative="less").pvalue
                out.append((pv, "+" if u_less < 0.05 else "-"))
        wil[a] = out
    if len(algs) >= 3:
        fr = stats.friedmanchisquare(*[key[:, j] for j in range(len(algs))])
        friedman = (float(fr.statistic), float(fr.pvalue))
    else:
        friedman = (float("nan"), float("nan"))
    return dict(algs=algs, names=names, mean=mean, std=std, best=best, median=median, ranks=ranks, mranks=mranks,
                wil=wil, friedman=friedman, avg_rank=ranks.mean(0))


def holm_posthoc(S):
    """Friedman post-hoc with the first algorithm as control: z-test on mean ranks, Holm step-down adjustment."""
    k = len(S["algs"]); n = len(S["names"])
    se = np.sqrt(k * (k + 1) / (6.0 * n))
    z = (S["avg_rank"][1:] - S["avg_rank"][0]) / se
    p = 2 * stats.norm.sf(np.abs(z))
    order = np.argsort(p); adj = np.empty_like(p); run = 0.0
    for i, j in enumerate(order):
        run = max(run, min(1.0, (len(p) - i) * p[j])); adj[j] = run
    return [(S["algs"][j + 1], float(z[j]), float(p[j]), float(adj[j])) for j in range(len(p))]


def md_table(header, rows, caption):
    s = "| " + " | ".join(header) + " |\n" + "|" + "|".join(["---"] * len(header)) + "|\n"
    for r in rows:
        s += "| " + " | ".join(r) + " |\n"
    return s + f"\n: {caption}\n\n"


def table_meanstd(S, caption, new):
    rows = []
    for i, n in enumerate(S["names"]):
        b = np.min([float(f"{m:.2E}") for m in S["mean"][i]])
        rm = [n, "Mean"] + [("**" + fmt(m) + "**") if float(f"{m:.2E}") == b else fmt(m) for m in S["mean"][i]]
        rmed = ["", "Median"] + [fmt(v) for v in S["median"][i]]
        rs = ["", "Std"] + [fmt(v) for v in S["std"][i]]
        rk = ["", "Rank"] + [f"{r:g}" for r in S["ranks"][i]]
        rows += [rm, rmed, rs, rk]
    rows.append(["Avg. rank", ""] + [f"{r:.2f}" for r in S["avg_rank"]])
    order = stats.rankdata(S["avg_rank"], method="min")
    rows.append(["Overall", ""] + [f"{int(r)}" for r in order])
    return md_table(["Fn", ""] + S["algs"], rows, caption)


def table_means(S, caption):
    """One line per function: mean with the rank in parentheses."""
    rows = []
    for i, n in enumerate(S["names"]):
        b = min(float(f"{m:.2E}") for m in S["mean"][i])
        rows.append([n] + [(f"**{fmt(m)}** ({r:g})" if float(f"{m:.2E}") == b else f"{fmt(m)} ({r:g})") for m, r in zip(S["mean"][i], S["ranks"][i])])
    order = stats.rankdata(S["avg_rank"], method="min")
    rows.append(["Mean rank"] + [f"{r:.2f}" for r in S["avg_rank"]])
    rows.append(["Place"] + [f"{int(r)}" for r in order])
    return md_table(["Function"] + S["algs"], rows, caption)


def write_summary(suites, path):
    """Mean, median, standard deviation, best value and rank of every algorithm on every function."""
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("suite,function,algorithm,mean,median,std,best,rank\n")
        for label, S in suites:
            for i, n in enumerate(S["names"]):
                for j, al in enumerate(S["algs"]):
                    fh.write(f"{label},{n},{al},{S['mean'][i, j]:.8e},{S['median'][i, j]:.8e},{S['std'][i, j]:.8e},{S['best'][i, j]:.8e},{S['ranks'][i, j]:g}\n")


def effect_size(x, y):
    """A = P(x < y) + 0.5 P(x = y): probability that a run of the first algorithm ends lower (better) than one of the second."""
    if np.allclose(x, y):
        return 0.5
    d = np.asarray(x)[:, None] - np.asarray(y)[None, :]
    return float((d < 0).mean() + 0.5 * (d == 0).mean())


def effects(D, suite, S, a):
    return np.array([effect_size(values(D, suite, n, S["algs"][0]), values(D, suite, n, a)) for n in S["names"]])


def table_effect(D, suite, S, caption):
    """Effect size A with the outcome of the Wilcoxon rank-sum test."""
    R = S["algs"][1:]
    E = {a: effects(D, suite, S, a) for a in R}
    rows = [[n] + [f"{E[a][i]:.2f} {'−' if S['wil'][a][i][1] == '-' else S['wil'][a][i][1]}" for a in R] for i, n in enumerate(S["names"])]
    rows.append(["Median A"] + [f"{np.median(E[a]):.2f}" for a in R])
    rows.append(["+ / = / −"] + [wtl(S, a) for a in R])
    return md_table(["Function"] + R, rows, caption)


def write_pvalues(D, suites, path):
    """All p-values and effect sizes in full precision."""
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("suite,function,algorithm,p_value,effect_size_A,outcome\n")
        for label, suite, S in suites:
            for a in S["algs"][1:]:
                for n, (p, o), e in zip(S["names"], S["wil"][a], effects(D, suite, S, a)):
                    fh.write(f"{label},{n},{a},{p:.6e},{e:.6f},{o}\n")


def wtl(S, a):
    o = [x[1] for x in S["wil"][a]]
    return f"{o.count('+')} / {o.count('=')} / {o.count('-')}"


def wtl_counts(S, a, idx=None):
    o = [x[1] for k, x in enumerate(S["wil"][a]) if idx is None or k in idx]
    return o.count("+"), o.count("="), o.count("-")


def table_eng(D, new, caption):
    algs = [new] + REF
    rows = []
    for pn in ("Spring", "Vessel", "Beam"):
        for lab, fn in (("Best", np.min), ("Mean", np.mean), ("Worst", np.max), ("Std", lambda v: np.std(v, ddof=1))):
            rows.append([pn if lab == "Best" else "", lab] + [f"{fn(D['eng']['res'][(pn, a)]['finals']):.6g}" for a in algs])
    return md_table(["Problem", ""] + algs, rows, caption)


def eng_design(D, new):
    out = {}
    for pn in ("Spring", "Vessel", "Beam"):
        r = D["eng"]["res"][(pn, new)]
        j = int(np.argmin(r["finals"]))
        x = r["xs"][j].copy()
        if pn == "Vessel":
            x[0] = np.round(x[0] / 0.0625) * 0.0625; x[1] = np.round(x[1] / 0.0625) * 0.0625
        cost, G = bench.RAW[pn](x[None, :])
        out[pn] = dict(x=x, cost=float(cost[0]), g=G[:, 0], feasible=bool(np.all(G[:, 0] <= 1e-9)),
                       nfeas=int(sum(bench.RAW[pn](np.atleast_2d(xx))[1].max() <= 1e-9 for xx in r["xs"])))
    return out


def table_time(D, new, caption):
    algs = [new] + REF
    names = [p[0] for p in D["cec"]["meta"]["problems"]]
    t = [np.mean([D["cec"]["res"][(n, a)]["time"] for n in names]) for a in algs]
    return md_table(algs, [[f"{x:.3f}" for x in t]], caption), dict(zip(algs, t))


# ----------------------------------------------------------------------------- figures
# All figures are drawn at the text width of the paper (17 cm) with 10-point type and saved at 600 dpi.
WIDTH = 6.69
STYLE = {"PSO": ("#1f77b4", "-", "o"), "DE": ("#1b8a3a", "--", "s"), "GWO": ("#6b6b6b", "-.", "^"),
         "WOA": ("#0e93a6", ":", "D"), "SCA": ("#8c7d00", (0, (6, 2)), "v"),
         "HHO": ("#7b52ab", (0, (3, 1, 1, 1, 1, 1)), "P"), "SHADE": ("#e07b00", (0, (4, 1.5)), "X")}
NEW_STYLE = ("#d62728", "-", "*")
RC = {"font.family": "sans-serif", "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"], "font.size": 10,
      "axes.titlesize": 10, "axes.labelsize": 10, "xtick.labelsize": 10, "ytick.labelsize": 10, "legend.fontsize": 10,
      "axes.titlelocation": "left", "axes.linewidth": 0.7, "legend.frameon": False, "savefig.bbox": "standard",
      "mathtext.fontset": "custom", "mathtext.rm": "sans"}


def _title(suite, fn):
    return fn if suite == "classical" else "CEC2017 F" + fn[1:]


def _power(v, _=None):
    return "0" if v == 0 else f"$10^{{{int(round(np.log10(v)))}}}$"


def _set_ticks(ax, ticks, fmt):
    ax.yaxis.set_major_locator(mt.FixedLocator(ticks)); ax.yaxis.set_major_formatter(mt.FuncFormatter(fmt))
    ax.yaxis.set_minor_locator(mt.NullLocator())


def _log_axis(ax, lo, hi):
    """Log axis; plain numbers when the range is narrow, powers of ten otherwise."""
    ax.set_yscale("log")
    d = np.log10(hi / lo)
    if d < 1.6:
        steps = (1, 2, 3, 5) if d > 0.75 else (1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 8)
        t = [m * 10.0 ** e for e in range(-3, 9) for m in steps]
        _set_ticks(ax, [v for v in t if lo * 0.97 <= v <= hi * 1.03], lambda v, _: f"{v:,.0f}" if v >= 10 else f"{v:g}")
    else:
        step = max(1, int(np.ceil(d / 6)))
        e = np.arange(np.ceil(np.log10(lo) - 0.02), np.floor(np.log10(hi) + 0.02) + 1)
        _set_ticks(ax, [10.0 ** k for k in e if k % step == 0], _power)
    r = (hi / lo) ** 0.06
    ax.set_ylim(lo / r, hi * r)


def _zero_log_axis(ax, smallest, hi):
    """Log axis with a true zero, for data that contain zeros."""
    e0, e1 = int(np.floor(np.log10(smallest))), int(np.floor(np.log10(hi)))
    linthresh = 10.0 ** e0
    ax.set_yscale("symlog", linthresh=linthresh)
    step = max(1, int(np.ceil((e1 - e0) / 5)))
    _set_ticks(ax, [0] + [10.0 ** k for k in range(e1, e0, -step)][::-1], _power)
    ax.set_ylim(-0.7 * linthresh, hi * 10.0 ** (0.05 * (e1 - e0) + 0.2))


def fig_conv(D, suite, new, fns, path):
    budget = D[suite]["meta"]["budget"]
    x = np.arange(1, 51) * (budget // 50) / 1000
    with plt.rc_context(RC):
        fig, axs = plt.subplots(3, 2, figsize=(WIDTH, 7.6))
        fig.subplots_adjust(left=0.135, right=0.985, top=0.965, bottom=0.135, hspace=0.36, wspace=0.31)
        for k, (ax, fn) in enumerate(zip(axs.ravel(), fns)):
            allv = []
            for j, a in enumerate(REF + [new]):
                c = curve(D, suite, fn, a); allv.append(c)
                col, ls, mk = NEW_STYLE if a == new else STYLE[a]
                ax.plot(x, c, color=col, ls=ls, marker=mk, lw=2.2 if a == new else 1.2, ms=8 if a == new else 4.5,
                        mec="white", mew=0.4, markevery=(j, 9), label=a, zorder=5 if a == new else 3)
            allv = np.array(allv); lo, hi = allv.min(), allv.max()
            if lo > 0:
                _log_axis(ax, lo, hi)
            elif lo == 0:
                _zero_log_axis(ax, allv[allv > 0].min(), hi)
            else:
                ax.margins(y=0.06)
                ax.yaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: f"{v:,.0f}".replace("-", "\u2212")))
            ax.set_title(_title(suite, fn)); ax.set_xlim(0, budget / 1000 * 1.02)
            ax.grid(alpha=0.35, lw=0.4); ax.set_axisbelow(True)
            if k > 3:
                ax.set_xlabel("Function evaluations (thousands)")
            if k % 2 == 0:
                ax.set_ylabel("Mean best value" if suite == "classical" else "Mean error")
        fig.align_ylabels(axs[:, 0])
        h, l = axs[0, 0].get_legend_handles_labels()
        fig.legend(h, l, loc="lower center", ncol=4, bbox_to_anchor=(0.55, 0.002), handlelength=3.6, columnspacing=1.6)
        fig.savefig(path, dpi=600); plt.close(fig)
    return fig


def fig_box(D, suite, new, fns, path):
    algs = [new] + REF
    with plt.rc_context(RC):
        fig, axs = plt.subplots(3, 2, figsize=(WIDTH, 7.6))
        fig.subplots_adjust(left=0.115, right=0.985, top=0.965, bottom=0.09, hspace=0.30, wspace=0.30)
        for k, (ax, fn) in enumerate(zip(axs.ravel(), fns)):
            data = [values(D, suite, fn, a) for a in algs]
            bp = ax.boxplot(data, patch_artist=True, widths=0.62, medianprops=dict(color="black", lw=1.6),
                            flierprops=dict(marker="o", markersize=3, markerfacecolor="none", markeredgewidth=0.7))
            for a, b in zip(algs, bp["boxes"]):
                b.set_facecolor(NEW_STYLE[0] if a == new else STYLE[a][0]); b.set_alpha(0.65)
                if a == new:
                    b.set_hatch("///")
            v = np.concatenate(data)
            if v.min() > 0:
                _log_axis(ax, v.min(), v.max())
            else:
                _zero_log_axis(ax, v[v > 0].min(), v.max())
            ax.set_title(_title(suite, fn)); ax.grid(alpha=0.35, lw=0.4, axis="y"); ax.set_axisbelow(True)
            ax.set_xticks(range(1, len(algs) + 1))
            ax.set_xticklabels(algs if k > 3 else [], rotation=45, ha="right", rotation_mode="anchor")
            if k % 2 == 0:
                ax.set_ylabel("Final error")
        fig.align_ylabels(axs[:, 0])
        fig.savefig(path, dpi=600); plt.close(fig)
    return fig


def fig_rank(panels, new, path):
    """panels: list of (S, title)."""
    with plt.rc_context(RC):
        fig, axs = plt.subplots(1, len(panels), figsize=(WIDTH, 2.75))
        fig.subplots_adjust(left=0.1, right=0.985, top=0.9, bottom=0.19, wspace=0.42)
        for ax, (S, t) in zip(np.atleast_1d(axs), panels):
            o = np.argsort(S["avg_rank"])[::-1]
            algs = [S["algs"][k] for k in o]
            bars = ax.barh(algs, S["avg_rank"][o], color=[NEW_STYLE[0] if a == new else "#8c8c8c" for a in algs], height=0.72)
            for a, b in zip(algs, bars):
                if a == new:
                    b.set_hatch("///"); b.set_edgecolor("white"); b.set_linewidth(0)
            for y, v in enumerate(S["avg_rank"][o]):
                ax.text(v + 0.15, y, f"{v:.2f}", va="center")
            ax.set_xlim(0, 10.2); ax.set_xticks([0, 2, 4, 6, 8]); ax.set_title(t); ax.tick_params(axis="y", length=0)
        fig.text(0.54, 0.02, "Friedman mean rank (lower is better)", ha="center")
        fig.savefig(path, dpi=600); plt.close(fig)
    return fig
