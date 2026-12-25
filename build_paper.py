# -*- coding: utf-8 -*-
"""Build the CSNO paper (.docx) from the raw results: statistics, tables, figures and text."""
import os, re, json, pickle, subprocess
import numpy as np
from scipy import stats
import analyze as A
import docx_utils as W

NEW = "CSNO"
OUT = "papers"; FILE = "CSNO_Cone_Snail_Optimizer"
os.makedirs(OUT, exist_ok=True); os.makedirs("fig", exist_ok=True)

REFS = {
 "shami": "T. M. Shami, A. A. El-Saleh, M. Alswaitti, Q. Al-Tashi, M. A. Summakieh, and S. Mirjalili, \"Particle swarm optimization: a comprehensive survey,\" IEEE Access, vol. 10, pp. 10031-10061, 2022, doi: 10.1109/ACCESS.2022.3142859.",
 "bilal": "Bilal, M. Pant, H. Zaheer, L. Garcia-Hernandez, and A. Abraham, \"Differential evolution: a review of more than two decades of research,\" Engineering Applications of Artificial Intelligence, vol. 90, art. 103479, 2020, doi: 10.1016/j.engappai.2020.103479.",
 "ahmad": "M. F. Ahmad, N. A. M. Isa, W. H. Lim, and K. M. Ang, \"Differential evolution: a recent review based on state-of-the-art works,\" Alexandria Engineering Journal, vol. 61, no. 5, pp. 3831-3872, 2022, doi: 10.1016/j.aej.2021.09.013.",
 "makhadmeh": "S. N. Makhadmeh, M. A. Al-Betar, I. A. Doush, M. A. Awadallah, S. Kassaymeh, S. Mirjalili, and R. A. Zitar, \"Recent advances in grey wolf optimizer, its versions and applications: review,\" IEEE Access, vol. 12, pp. 22991-23028, 2024, doi: 10.1109/ACCESS.2023.3304889.",
 "nadimi": "M. H. Nadimi-Shahraki, H. Zamani, Z. Asghari Varzaneh, and S. Mirjalili, \"A systematic review of the whale optimization algorithm: theoretical foundation, improvements, and hybridizations,\" Archives of Computational Methods in Engineering, vol. 30, no. 7, pp. 4113-4159, 2023, doi: 10.1007/s11831-023-09928-7.",
 "abualigah": "L. Abualigah and A. Diabat, \"Advances in sine cosine algorithm: a comprehensive survey,\" Artificial Intelligence Review, vol. 54, no. 4, pp. 2567-2608, 2021, doi: 10.1007/s10462-020-09909-3.",
 "alabool": "H. M. Alabool, D. Alarabiat, L. Abualigah, and A. A. Heidari, \"Harris hawks optimization: a comprehensive review of recent variants and applications,\" Neural Computing and Applications, vol. 33, no. 15, pp. 8939-8980, 2021, doi: 10.1007/s00521-021-05720-5.",
 "carrasco": "J. Carrasco, S. García, M. M. Rueda, S. Das, and F. Herrera, \"Recent trends in the use of statistical tests for comparing swarm and evolutionary computing algorithms: practical guidelines and a critical review,\" Swarm and Evolutionary Computation, vol. 54, art. 100665, 2020, doi: 10.1016/j.swevo.2020.100665.",
 "aranha": "C. Aranha, C. L. Camacho Villalón, F. Campelo, M. Dorigo, R. Ruiz, M. Sevaux, K. Sörensen, and T. Stützle, \"Metaphor-based metaheuristics, a call for action: the elephant in the room,\" Swarm Intelligence, vol. 16, no. 1, pp. 1-6, 2022, doi: 10.1007/s11721-021-00202-9.",
 "camacho": "C. L. Camacho-Villalón, M. Dorigo, and T. Stützle, \"Exposing the grey wolf, moth-flame, whale, firefly, bat, and antlion algorithms: six misleading optimization techniques inspired by bestial metaphors,\" International Transactions in Operational Research, vol. 30, no. 6, pp. 2945-2971, 2023, doi: 10.1111/itor.13176.",
 "kudela": "J. Kudela, \"A critical problem in benchmarking and analysis of evolutionary computation methods,\" Nature Machine Intelligence, vol. 4, no. 12, pp. 1238-1245, 2022, doi: 10.1038/s42256-022-00579-0.",
 "kumar": "A. Kumar, G. Wu, M. Z. Ali, R. Mallipeddi, P. N. Suganthan, and S. Das, \"A test-suite of non-convex constrained optimization problems from the real-world and some baseline results,\" Swarm and Evolutionary Computation, vol. 56, art. 100693, 2020, doi: 10.1016/j.swevo.2020.100693.",
 "piotrowski": "A. P. Piotrowski, J. J. Napiorkowski, and A. E. Piotrowska, \"Choice of benchmark optimization problems does matter,\" Swarm and Evolutionary Computation, vol. 83, art. 101378, 2023, doi: 10.1016/j.swevo.2023.101378.",
 "latorre": "A. LaTorre, D. Molina, E. Osaba, J. Poyatos, J. Del Ser, and F. Herrera, \"A prescription of methodological guidelines for comparing bio-inspired optimization algorithms,\" Swarm and Evolutionary Computation, vol. 67, art. 100973, 2021, doi: 10.1016/j.swevo.2021.100973.",
 "yeung": "H. Y. Yeung, I. B. L. Ramiro, D. B. Andersen, T. L. Koch, A. Hamilton, W. E. Bjørn-Yoshimoto, S. Espino, S. Y. Vakhrushev, K. B. Pedersen, N. de Haan, A. L. Hipgrave Ederveen, B. M. Olivera, J. G. Knudsen, H. Bräuner-Osborne, K. T. Schjoldager, J. J. Holst, and H. Safavi-Hemami, \"Fish-hunting cone snail disrupts prey's glucose homeostasis with weaponized mimetics of somatostatin and insulin,\" Nature Communications, vol. 15, art. 6408, 2024, doi: 10.1038/s41467-024-50470-2.",
 "ratibou": "Z. Ratibou, N. Inguimbert, and S. Dutertre, \"Predatory and defensive strategies in cone snails,\" Toxins, vol. 16, no. 2, art. 94, 2024, doi: 10.3390/toxins16020094.",
 "torres": "J. P. Torres, Z. Lin, M. Watkins, P. Flórez Salcedo, R. P. Baskin, S. Elhabian, H. Safavi-Hemami, D. Taylor, J. Tun, G. P. Concepcion, N. Saguil, A. A. Yanagihara, Y. Fang, J. R. McArthur, H.-S. Tae, R. K. Finol-Urdaneta, B. D. Özpolat, B. M. Olivera, and E. W. Schmidt, \"Small-molecule mimicry hunting strategy in the imperial cone snail, Conus imperialis,\" Science Advances, vol. 7, no. 11, art. eabf2704, 2021, doi: 10.1126/sciadv.abf2704.",
 "hippo": "M. H. Amiri, N. Mehrabi Hashjin, M. Montazeri, S. Mirjalili, and N. Khodadadi, \"Hippopotamus optimization algorithm: a novel nature-inspired optimization algorithm,\" Scientific Reports, vol. 14, art. 5032, 2024, doi: 10.1038/s41598-024-54910-3.",
 "sma": "S. Li, H. Chen, M. Wang, A. A. Heidari, and S. Mirjalili, \"Slime mould algorithm: a new method for stochastic optimization,\" Future Generation Computer Systems, vol. 111, pp. 300-323, 2020, doi: 10.1016/j.future.2020.03.055.",
 "shms": "A. J. Kulkarni, I. R. Kale, A. Shastri, and A. Khandekar, \"Snail homing and mating search algorithm: a novel bio-inspired metaheuristic algorithm,\" Soft Computing, vol. 28, no. 17-18, pp. 10629-10668, 2024, doi: 10.1007/s00500-024-09858-x.",
 "fso": "G.-Y. Liu, J.-S. Pan, S.-C. Chu, R.-Y. Wang, B.-X. Yang, Y. Yu, and S. Mirjalili, \"Freshwater snail optimizer: a bio-inspired optimizer for engineering design problems,\" Revista Internacional de Métodos Numéricos para Cálculo y Diseño en Ingeniería, vol. 41, no. 4, 2025, doi: 10.23967/j.rimni.2025.10.72114.",
 "archer": "F. Zitouni, S. Harous, A. Belkeram, and L. E. B. Hammou, \"The archerfish hunting optimizer: a novel metaheuristic algorithm for global optimization,\" arXiv preprint arXiv:2102.02134, 2021.",
 "mantis": "J. A. Sánchez Cortez, H. Peraza Vázquez, and A. F. Peña Delgado, \"A novel bio-inspired optimization algorithm based on mantis shrimp survival tactics,\" Mathematics, vol. 13, no. 9, art. 1500, 2025, doi: 10.3390/math13091500.",
 "cec17py": "D. Tilley, \"cec2017-py: Python implementation of the CEC 2017 single objective benchmark functions,\" software repository, https://github.com/tilleyd/cec2017-py (accessed December 2026).",
 "imode": "K. M. Sallam, S. M. Elsayed, R. K. Chakrabortty, and M. J. Ryan, \"Improved multi-operator differential evolution algorithm for solving unconstrained problems,\" in Proc. IEEE Congress on Evolutionary Computation (CEC), Glasgow, UK, 2020, pp. 1-8, doi: 10.1109/CEC48606.2020.9185577.",
 "sallamrl": "K. M. Sallam, S. M. Elsayed, R. K. Chakrabortty, and M. J. Ryan, \"Evolutionary framework with reinforcement learning-based mutation adaptation,\" IEEE Access, vol. 8, pp. 194045-194071, 2020, doi: 10.1109/ACCESS.2020.3033593.",
 "sallamland": "K. M. Sallam, S. M. Elsayed, R. A. Sarker, and D. L. Essam, \"Landscape-assisted multi-operator differential evolution for solving constrained optimization problems,\" Expert Systems with Applications, vol. 162, art. 113033, 2020, doi: 10.1016/j.eswa.2019.113033.",
 "sharma": "M. Sharma, M. López-Ibáñez, and D. Kazakov, \"Unified framework for the adaptive operator selection of discrete parameters,\" arXiv preprint arXiv:2005.05613, 2020.",
 "tian": "Y. Tian, X. Li, H. Ma, X. Zhang, K. C. Tan, and Y. Jin, \"Deep reinforcement learning based adaptive operator selection for evolutionary multi-objective optimization,\" IEEE Transactions on Emerging Topics in Computational Intelligence, vol. 7, no. 4, pp. 1051-1064, 2023, doi: 10.1109/TETCI.2022.3146882.",
 "tanabe": "R. Tanabe and A. Fukunaga, \"Reviewing and benchmarking parameter control methods in differential evolution,\" IEEE Transactions on Cybernetics, vol. 50, no. 3, pp. 1170-1184, 2020, doi: 10.1109/TCYB.2019.2892735.",
 "chakraborty": "S. Chakraborty, A. K. Saha, A. E. Ezugwu, J. O. Agushaka, R. Abu Zitar, and L. Abualigah, \"Differential evolution and its applications in image processing problems: a comprehensive review,\" Archives of Computational Methods in Engineering, vol. 30, no. 2, pp. 985-1040, 2023, doi: 10.1007/s11831-022-09825-5.",
 "bajpai": "P. Bajpai, O. Anicho, A. K. Nagar, and J. C. Bansal, \"Dynamic mutation strategy selection in differential evolution using perturbed adaptive pursuit,\" SN Computer Science, vol. 5, no. 6, art. 771, 2024, doi: 10.1007/s42979-024-03062-2.",
 "kudela23": "J. Kudela, \"The evolutionary computation methods no one should use,\" arXiv preprint arXiv:2301.01984, 2023.",
 "jawad": "M. M. Jawad, M. T. Younis, and A. T. Sadiq, \"Solving flexible job-shop scheduling problem using harmony search-based meerkat clan algorithm,\" IAES International Journal of Artificial Intelligence, vol. 11, no. 2, pp. 423-431, 2022, doi: 10.11591/ijai.v11.i2.pp423-431.",
 "crow": "Z. O. Ahmed and A. A. Khorsheed, \"Biometric key generation using crow algorithm,\" Indonesian Journal of Electrical Engineering and Computer Science, vol. 21, no. 1, pp. 208-214, 2021, doi: 10.11591/ijeecs.v21.i1.pp208-214.",
}

CL_GROUPS = [("unimodal functions F1-F7", [f"F{k}" for k in range(1, 8)]), ("multimodal functions F8-F13", [f"F{k}" for k in range(8, 14)]),
             ("fixed-dimension functions F14-F23", [f"F{k}" for k in range(14, 24)])]
CEC_GROUPS = [("unimodal functions (F1, F3)", ["C1", "C3"]), ("simple multimodal functions (F4-F10)", [f"C{k}" for k in range(4, 11)]),
              ("hybrid functions (F11-F20)", [f"C{k}" for k in range(11, 21)]), ("composition functions (F21-F30)", [f"C{k}" for k in range(21, 31)])]
ORD = {1: "first", 2: "second", 3: "third", 4: "fourth", 5: "fifth", 6: "sixth", 7: "seventh", 8: "eighth", 9: "ninth", 10: "tenth"}


def ordinal(k): return ORD[int(k)]
def pos(S, j=0): return int(stats.rankdata(S["avg_rank"], method="min")[j])
def wtl(S, a): return A.wtl_counts(S, a)
def wtls(S, a): return "{}/{}/{}".format(*wtl(S, a))


def nl(xs):
    xs = list(xs)
    return "none" if not xs else xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


# ----------------------------------------------------------------------------- data
def cec_meta(names, dim, budget):
    return dict(problems=[(n, dim, 100.0 * int(n[1:]), "cec2017") for n in names], budget=budget)


def load():
    D = A.load()
    P = lambda f: pickle.load(open(f, "rb"))
    d30 = P("res_d30.pkl"); n30 = [p[0] for p in d30["meta"]["problems"]]
    D["d30"] = dict(meta=cec_meta(n30, 30, 300000), res=d30["res"])
    for key, base in (("abl", "CSNO"), ("sens", "default")):
        d = P(f"res_{key}.pkl"); r = dict(d["res"]); pn = [p[0] for p in d["meta"]["problems"]]
        for n in pn:
            r[(n, base)] = D["cec"]["res"][(n, "CSNO")]
        D[key] = dict(meta=cec_meta(pn, 10, 100000), res=r, algos=list(d["meta"]["algos"]))
    for key, src, dim, bud in (("pop10", "n100", 10, 100000), ("pop30", "n100d30", 30, 300000)):
        d = P(f"res_{src}.pkl"); r = dict(d["res"]); pn = [p[0] for p in d["meta"]["problems"]]
        base = D["cec"] if dim == 10 else D["d30"]
        for n in pn:
            r[(n, "CSNO")] = base["res"][(n, "CSNO")]; r[(n, "SHADE")] = base["res"][(n, "SHADE")]
        D[key] = dict(meta=cec_meta(pn, dim, bud), res=r)
    return D


def group_ranks(S, groups):
    out = []
    for gname, members in groups:
        idx = [S["names"].index(m) for m in members if m in S["names"]]
        if not idx:
            continue
        gr = S["ranks"][idx].mean(0)
        out.append((gname, float(gr[0]), int(stats.rankdata(gr, method="min")[0]), S["algs"][int(np.argmin(gr))], float(gr.min())))
    return out


def firsts(S, which="ranks"):
    R = S[which]
    return [S["names"][i] for i in range(len(S["names"])) if R[i, 0] == R[i].min()]


# ----------------------------------------------------------------------------- text blocks driven by the data
def suite_paragraph(S, tabno, what, groups):
    f_mean, f_med = firsts(S, "ranks"), firsts(S, "mranks")
    better = [a for j, a in enumerate(S["algs"]) if j and S["avg_rank"][j] < S["avg_rank"][0]]
    worse = [a for j, a in enumerate(S["algs"]) if j and S["avg_rank"][j] > S["avg_rank"][0]]
    s = (f"Table {tabno} reports the mean, the median, the standard deviation and the rank (on the mean) of the eight algorithms on {what}. "
         f"CSNO obtains a mean rank of {S['avg_rank'][0]:.2f} and is placed {ordinal(pos(S))} of eight. ")
    s += (f"{nl(better)} obtain{'s' if len(better) == 1 else ''} a lower (better) mean rank" if better else "No reference algorithm obtains a lower mean rank")
    s += (f"; {nl(worse)} obtain{'s' if len(worse) == 1 else ''} a higher one. " if worse else ". ")
    s += (f"CSNO has the best mean, alone or tied at the printed precision, on {len(f_mean)} of the {len(S['names'])} functions and the best median on {len(f_med)}. "
          "The two counts differ where a few runs of one algorithm end far from the others, so the count of best means should not be read as a count of wins; "
          "the pairwise tests of Section 5.4 are the appropriate basis for that. ")
    for gname, gr, gp, bestalg, bestval in group_ranks(S, groups):
        s += f"On the {gname} its mean rank is {gr:.2f} ({ordinal(gp)} of eight; best in this group: {bestalg}, {bestval:.2f}). "
    return s


def bias_paragraph(Sc):
    zero = ["F1", "F2", "F3", "F4", "F6", "F7", "F9", "F10", "F11"]
    zi = [Sc["names"].index(z) for z in zero]; oi = [i for i in range(len(Sc["names"])) if i not in zi]
    zr, orr = Sc["ranks"][zi].mean(0), Sc["ranks"][oi].mean(0)
    t = [Sc["algs"].index(a) for a in ("GWO", "WOA", "HHO")]
    return ("The classical set must be read with care. In nine of its functions (F1-F4, F6, F7 and F9-F11) the optimum lies at the origin, which is also the centre of the search domain. "
            "GWO, WOA and HHO contain update rules that contract the population towards the origin or the centre of the domain, which gives them an advantage on such functions that does not carry over to "
            "problems whose optimum is located elsewhere [@kudela]. In a test of 90 methods, Kudela reports such a centre bias for GWO, WOA, HHO and SCA but not for PSO and DE [@kudela23]. The data are consistent with this for the first three: on these nine functions the mean ranks of GWO, WOA and HHO are "
            f"{zr[t[0]]:.2f}, {zr[t[1]]:.2f} and {zr[t[2]]:.2f}, whereas on the remaining 14 functions they are {orr[t[0]]:.2f}, {orr[t[1]]:.2f} and {orr[t[2]]:.2f}. "
            f"SCA, with {zr[Sc['algs'].index('SCA')]:.2f} and {orr[Sc['algs'].index('SCA')]:.2f}, ranks low on both groups. "
            f"For CSNO the corresponding figures are {zr[0]:.2f} and {orr[0]:.2f}. The shifted and rotated CEC2017 functions are not affected by this bias and are the more informative test.")


def holm_rows(suites):
    rows = []
    for label, S in suites:
        for a, z, p, padj in A.holm_posthoc(S):
            verdict = "not significant" if padj >= 0.05 else ("CSNO better" if z > 0 else "CSNO worse")
            rows.append([label, a, f"{S['avg_rank'][S['algs'].index(a)]:.2f}", f"{z:+.2f}", f"{p:.2E}", f"{padj:.2E}", verdict])
            label = ""
    return rows


def variant_table(D, key, base, caption, groups):
    variants = [a for a in D[key]["algos"] if a != base]
    S = A.suite_stats(D, key, base, REF=variants)
    order = stats.rankdata(S["avg_rank"], method="min")
    rows = []
    for j, a in enumerate(S["algs"]):
        row = [a + (" (full method)" if (j == 0 and key == "abl") else ""), f"{S['avg_rank'][j]:.2f}", f"{int(order[j])}"]
        if groups:
            for gname, members in CEC_GROUPS:
                idx = [S["names"].index(m) for m in members if m in S["names"]]
                row.append(f"{S['ranks'][idx, j].mean():.2f}" if idx else "-")
        row.append("-" if j == 0 else "{} / {} / {}".format(*wtl(S, a)))
        rows.append(row)
    head = ["Variant", "Mean rank", "Position"] + (["Unimodal", "Multimodal", "Hybrid", "Composition"] if groups else []) + [("Full method" if key == "abl" else "Default") + " vs variant (+ / = / −)"]
    return A.md_table(head, rows, caption), S


MODEL = r"""
Throughout the paper a population of $N$ candidate solutions $\mathbf{x}_i \in \mathbb{R}^{D}$, $i = 1,\dots,N$, is maintained inside the box $[\mathbf{l}, \mathbf{u}]$, and $f$ is the objective to be minimised. The initial population is sampled uniformly,

$$\mathbf{x}_i = \mathbf{l} + \mathbf{r}_i \odot (\mathbf{u} - \mathbf{l}), \qquad \mathbf{r}_i \sim U(0,1)^{D}. \qquad (1)$$

The search progress is measured by the fraction of the evaluation budget that has been used, $\tau = FE / FE_{\max} \in [0,1]$. $r$ denotes a scalar drawn from $U(0,1)$, $\boldsymbol{\varepsilon}$ a vector drawn from $\mathcal{N}(0, \mathbf{I})$, $\odot$ the element-wise product, and $r_1, r_2, r_3$ indices of population members drawn at random and different from $i$.

### 3.1 Dose and injection depth

CSNO keeps two scalar memories $\mu_F$ and $\mu_{CR}$, both initialised to 0.5. At every iteration each snail $i$ draws a dose $F_i$ and an injection depth $CR_i$:

$$F_i = \min\{1, \max\{0.05,\ \mu_F + 0.1\,c_i\}\}, \qquad CR_i = \min\{1, \max\{0,\ \mu_{CR} + 0.1\,n_i\}\}, \qquad (2)$$

where $c_i$ is a standard Cauchy variate and $n_i$ a standard normal variate. The elite set $E$ contains the $n_E = \max(2, \mathrm{round}(0.2N))$ best solutions, and $\bar{\mathbf{e}}$ is its centroid.

### 3.2 The three toxins

Each snail applies one of three toxins, chosen with equal probability $1/3$.

*Harpoon strike (hook-and-line).* The snail aims at one prey chosen at random among the elite, $\mathbf{e} \in E$:

$$\mathbf{v}_i = \mathbf{x}_i + F_i(\mathbf{e} - \mathbf{x}_i) + F_i(\mathbf{x}_{r_1} - \mathbf{x}_{r_2}). \qquad (3)$$

*Net engulfment.* After sedation the shoal is enclosed by a net that contracts around the centre of the elite. The contraction is wide at the beginning and tightens with $\tau$, while a differential term gains weight as the net closes:

$$\mathbf{v}_i = \bar{\mathbf{e}} + (1-\tau)\,\boldsymbol{\varepsilon} \odot (\mathbf{x}_i - \bar{\mathbf{e}}) + \tau F_i(\mathbf{x}_{r_1} - \mathbf{x}_{r_2}). \qquad (4)$$

*Chemical lure.* Prey is drawn out from elsewhere in the population, independently of the position of the snail:

$$\mathbf{v}_i = \mathbf{x}_{r_1} + F_i(\mathbf{x}_{r_2} - \mathbf{x}_{r_3}). \qquad (5)$$

### 3.3 Envenomation and selection

The venom reaches only part of the prey. Coordinate $j$ of the trial solution is taken from $\mathbf{v}_i$ with probability $CR_i$, and one randomly chosen coordinate $j_{rand}$ is always taken from it:

$$u_{ij} = \begin{cases} v_{ij}, & \text{if } r_{ij} < CR_i \text{ or } j = j_{rand},\\ x_{ij}, & \text{otherwise.}\end{cases} \qquad (6)$$

A coordinate that leaves the box is placed half-way between the violated bound and the parent, $u_{ij} = (l_j + x_{ij})/2$ or $u_{ij} = (u_j + x_{ij})/2$. The prey is ingested only if it is not worse than the current solution:

$$\mathbf{x}_i \leftarrow \mathbf{u}_i \quad \text{if } f(\mathbf{u}_i) \le f(\mathbf{x}_i). \qquad (7)$$

### 3.4 Adaptation of dose and depth

Let $S$ be the set of snails that strictly improved in the current iteration, $\Delta_s = f(\mathbf{x}_s) - f(\mathbf{u}_s)$ their gains and $w_s = \Delta_s / \sum_{q \in S}\Delta_q$. The memories move towards the successful values, weighted by the size of the improvement, with learning rate $c = 0.1$:

$$\mu_F \leftarrow (1-c)\mu_F + c\,\frac{\sum_{s \in S} w_s F_s^2}{\sum_{s \in S} w_s F_s}, \qquad \mu_{CR} \leftarrow (1-c)\mu_{CR} + c \sum_{s \in S} w_s CR_s. \qquad (8)$$

### 3.5 Components that were examined and not retained

Two further components were part of the first version of the method. They are described here because they are evaluated in the ablation study of Section 5.7, where neither was supported by the data.

*Defensive toxin.* A fourth operator moved the snail away from a solution $\mathbf{w}$ drawn from the poorer half of the population and added a heavy-tailed step, $\mathbf{v}_i = \mathbf{x}_i + r F_i(\mathbf{x}_i - \mathbf{w}) + 0.005\,(1-\tau)\,\mathbf{L} \odot (\mathbf{u} - \mathbf{l})$, where each component of $\mathbf{L}$ is $a / |b|^{1/\beta}$ with $\beta = 1.5$, $b \sim \mathcal{N}(0,1)$ and $a \sim \mathcal{N}(0, \sigma_\beta^2)$, $\sigma_\beta = \left[\Gamma(1+\beta)\sin(\pi\beta/2) \big/ \left(\Gamma((1+\beta)/2)\,\beta\,2^{(\beta-1)/2}\right)\right]^{1/\beta}$.

*Adaptive composition.* Instead of equal probabilities, the probabilities $\pi_k$ of the $K$ toxins were adapted every iteration towards a target proportional to a credit $\rho_k$,

$$\pi_k^{*} = p_{\min} + (1 - K p_{\min})\,\frac{\rho_k}{\sum_{q}\rho_q}, \qquad \boldsymbol{\pi} \leftarrow 0.8\,\boldsymbol{\pi} + 0.2\,\boldsymbol{\pi}^{*}, \qquad p_{\min} = 0.05. \qquad (9)$$

Two credits were tried, both computed per use of the toxin so that a frequently used toxin is not favoured for that reason alone. With $U_k$ the set of snails that used toxin $k$ in the iteration, the success-rate credit is $\rho_k = |U_k \cap S| / |U_k|$ and the improvement credit is $\rho_k = \sum_{s \in U_k \cap S} \Delta_s / |U_k|$.
"""

PSEUDO = """Algorithm 1. Cone Snail Optimizer (CSNO)
 1: Input: f, bounds l and u, population size N, budget FEmax
 2: Initialise X by Eq. (1) and evaluate; muF = muCR = 0.5
 3: while FE < FEmax do
 4:     tau = FE / FEmax; build elite set E (best 20%) and its centroid
 5:     for each snail i do
 6:         draw a toxin uniformly from {harpoon, net, lure}
 7:         draw dose F_i and depth CR_i by Eq. (2)
 8:         build v_i with Eq. (3), (4) or (5)
 9:         build u_i by Eq. (6); repair bound violations
10:     end for
11:     evaluate all u_i; record strict improvements S
12:     update muF and muCR by Eq. (8)
13:     replace x_i by u_i where f(u_i) <= f(x_i)   (Eq. 7)
14: end while
15: Output: best solution found"""


def make_md(D):
    Sc = A.suite_stats(D, "classical", NEW); Se = A.suite_stats(D, "cec", NEW); S3 = A.suite_stats(D, "d30", NEW)
    six = ["C1", "C5", "C10", "C12", "C21", "C30"]
    A.fig_rank([(Sc, "23 classical functions"), (Se, "CEC2017, D = 10"), (S3, "CEC2017, D = 30")], NEW, "fig/CSNO_rank.png")
    A.fig_conv(D, "classical", NEW, ["F1", "F5", "F8", "F9", "F12", "F21"], "fig/CSNO_conv_classical.png")
    A.fig_conv(D, "cec", NEW, six, "fig/CSNO_conv_cec10.png")
    A.fig_conv(D, "d30", NEW, six, "fig/CSNO_conv_cec30.png")
    A.fig_box(D, "cec", NEW, six, "fig/CSNO_box_cec10.png")

    # ------------------------------------------------ pairwise and overall tests
    def wsent(S, tabno, what):
        return f"Table {tabno} ({what}): " + ", ".join(f"{a} {wtls(S, a)}" for a in A.REF) + ". "
    wil = ("Tables 6 to 8 give the p-values of the two-sided Wilcoxon rank-sum test between CSNO and each reference algorithm, with the outcome at the 0.05 level: '+' when CSNO is significantly better, "
           "'-' when it is significantly worse and '=' when the difference is not significant. The counts of +/=/- are as follows. "
           + wsent(Sc, 6, "classical") + wsent(Se, 7, "CEC2017, D = 10") + wsent(S3, 8, "CEC2017, D = 30")
           + "These are per-function tests without correction for multiplicity; with seven comparisons on each function, a few of the individual outcomes can be expected to be significant by chance, "
             "so the tables should be read through their totals and not function by function. ")
    fr = ("For the overall comparison, the Friedman test rejects the hypothesis of equal performance on the three suites "
          f"(classical: chi-square = {Sc['friedman'][0]:.2f}, p = {Sc['friedman'][1]:.2E}; CEC2017 D = 10: chi-square = {Se['friedman'][0]:.2f}, p = {Se['friedman'][1]:.2E}; "
          f"CEC2017 D = 30: chi-square = {S3['friedman'][0]:.2f}, p = {S3['friedman'][1]:.2E}). Table 9 gives the post-hoc comparison of CSNO, taken as control, with each reference algorithm, "
          "using the z-statistic on the difference of mean ranks and the Holm step-down adjustment of the p-values. ")

    def holm_sent(label, S):
        H = A.holm_posthoc(S)
        b = [a for a, z, p, pa in H if pa < 0.05 and z > 0]; w = [a for a, z, p, pa in H if pa < 0.05 and z < 0]; n = [a for a, z, p, pa in H if pa >= 0.05]
        return (f"On {label}, CSNO is significantly better than {nl(b)}" + (f", significantly worse than {nl(w)}" if w else "") + f", and not significantly different from {nl(n)}. ")
    fr += holm_sent("the classical functions", Sc) + holm_sent("CEC2017 with D = 10", Se) + holm_sent("CEC2017 with D = 30", S3)

    def shade_sig(S):
        z, pa = [(z, pa) for a, z, p, pa in A.holm_posthoc(S) if a == "SHADE"][0]
        return "not significantly different from" if pa >= 0.05 else ("significantly better than" if z > 0 else "significantly worse than")
    sh10, sh30 = shade_sig(Se), shade_sig(S3)
    both_ns = sh10 == sh30 == "not significantly different from"
    fr += ("In particular, the mean ranks of CSNO and SHADE are "
           f"{Se['avg_rank'][0]:.2f} and {Se['avg_rank'][Se['algs'].index('SHADE')]:.2f} with D = 10 and {S3['avg_rank'][0]:.2f} and {S3['avg_rank'][S3['algs'].index('SHADE')]:.2f} with D = 30; "
           + ("the difference is not significant in either dimension according to this test, so the ordering of these two algorithms by mean rank alone carries no weight. " if both_ns else
              f"according to this test CSNO is {sh10} SHADE with D = 10 and {sh30} SHADE with D = 30. "))
    shade_phrase = ("not significantly different from SHADE in either dimension" if both_ns else f"{sh10} SHADE with $D = 10$ and {sh30} SHADE with $D = 30$")
    shade_plain = shade_phrase.replace("$", "")

    # ------------------------------------------------ population size
    def popstats(key):
        return (A.suite_stats(D, key, "CSNO-100", REF=["SHADE-100", "CSNO", "SHADE"]),
                A.suite_stats(D, key, "CSNO", REF=["SHADE", "CSNO-100", "SHADE-100"]),
                A.suite_stats(D, key, "SHADE-100", REF=["SHADE", "CSNO", "CSNO-100"]))
    P10, P10b, P10s = popstats("pop10"); P30, P30b, P30s = popstats("pop30")

    def poprow(label, S, Sb, Ss):
        r = dict(zip(S["algs"], S["avg_rank"]))
        sp = lambda t: t.replace("/", " / ")
        return [label, f"{r['CSNO']:.2f}", f"{r['SHADE']:.2f}", f"{r['CSNO-100']:.2f}", f"{r['SHADE-100']:.2f}",
                sp(wtls(Sb, "SHADE")), sp(wtls(S, "SHADE-100")), sp(wtls(S, "CSNO")), sp(wtls(Ss, "SHADE"))]
    tab_pop = A.md_table(["Suite", "Rank CSNO (N=30)", "Rank SHADE (N=30)", "Rank CSNO-100", "Rank SHADE-100", "CSNO vs SHADE (N=30)", "CSNO-100 vs SHADE-100", "CSNO-100 vs CSNO", "SHADE-100 vs SHADE"],
                         [poprow("CEC2017, D = 10", P10, P10b, P10s), poprow("CEC2017, D = 30", P30, P30b, P30s)],
                         "Table 10. Effect of the population size. Mean ranks are computed among the four configurations; the last four columns give the Wilcoxon rank-sum counts (+ / = / −) of the first configuration against the second over the 29 functions.")
    a10, a30 = wtl(P10, "SHADE-100"), wtl(P30, "SHADE-100")
    b10, b30 = wtl(P10b, "SHADE"), wtl(P30b, "SHADE")
    c10, c30 = wtl(P10, "CSNO"), wtl(P30, "CSNO")
    s10, s30 = wtl(P10s, "SHADE"), wtl(P30s, "SHADE")
    pop = ("All algorithms above use a population of 30. SHADE is normally run with a larger population, and the sensitivity study of Section 5.8 shows that CSNO also benefits from one when the budget is "
           "$10{,}000 \\times D$. To avoid comparing against a handicapped reference, CSNO and SHADE were therefore also run with $N = 100$ (denoted CSNO-100 and SHADE-100) on CEC2017 with both dimensions, "
           "with the same budgets. Table 10 summarises the four configurations. "
           f"With $D = 10$, the larger population is significantly better than the smaller one on {c10[0]} functions and worse on {c10[2]} for CSNO, and better on {s10[0]} and worse on {s10[2]} for SHADE. "
           f"With $D = 30$ the corresponding figures are {c30[0]} and {c30[2]} for CSNO and {s30[0]} and {s30[2]} for SHADE. "
           f"The record of CSNO against SHADE (wins/ties/losses) is {b10[0]}/{b10[1]}/{b10[2]} with $N = 30$ and {a10[0]}/{a10[1]}/{a10[2]} with $N = 100$ for $D = 10$, "
           f"and {b30[0]}/{b30[1]}/{b30[2]} with $N = 30$ and {a30[0]}/{a30[1]}/{a30[2]} with $N = 100$ for $D = 30$. ")
    verdict = [(lab, "ahead" if x[0] > x[2] else "behind" if x[0] < x[2] else "level")
               for lab, x in (("D = 10 with N = 30", b10), ("D = 10 with N = 100", a10), ("D = 30 with N = 30", b30), ("D = 30 with N = 100", a30))]
    ahead = [l for l, v in verdict if v == "ahead"]; behind = [l for l, v in verdict if v == "behind"]; level = [l for l, v in verdict if v == "level"]
    pop += ("In terms of these counts CSNO is "
            + "; ".join(x for x in [f"ahead of SHADE for {nl(ahead)}" if ahead else "", f"behind SHADE for {nl(behind)}" if behind else "", f"level with SHADE for {nl(level)}" if level else ""] if x) + ". ")

    # ------------------------------------------------ ablation
    tab_abl, Sa = variant_table(D, "abl", "CSNO", "Table 11. Ablation study on the 29 CEC2017 functions with D = 10 (30 runs). Ranks are computed among the nine variants on the mean error; lower is better. The last column counts the functions on which the full method is significantly better (+), equivalent (=) or significantly worse (−) than the variant (Wilcoxon rank-sum test, 0.05 level).", True)
    L = {a: wtl(Sa, a) for a in Sa["algs"][1:]}
    removed = ["no-harpoon", "no-net", "no-lure", "fixed-dose"]; added = ["plus-defence", "adaptive-count", "adaptive-gain", "first-version"]
    ph = lambda a: f"{a} ({L[a][0]} worse than the full method, {L[a][2]} better)"
    abl = ("Eight variants were run to measure the contribution of each component. Four variants remove something from the method: one of the three toxins (no-harpoon, no-net, no-lure, the two remaining toxins being used with equal probability) "
           "or the adaptation of dose and depth (fixed-dose, both memories frozen at 0.5). Four variants add the components of Section 3.5: the defensive toxin with equal probabilities for four toxins (plus-defence), "
           "the adaptive composition of Eq. (9) over the three toxins with the success-rate credit (adaptive-count) or the improvement credit (adaptive-gain), and the first version of the method, which had four toxins and the "
           f"success-rate credit (first-version). Table 11 gives the results. The full method is placed {ordinal(pos(Sa))} of nine by mean rank ({Sa['avg_rank'][0]:.2f}). "
           "For the variants that remove a component, the numbers of functions on which the variant is significantly worse and better than the full method are: " + "; ".join(ph(a) for a in removed) + ". "
           "For the variants that add a component they are: " + "; ".join(ph(a) for a in added) + ". ")
    need = [a for a in removed if L[a][0] > L[a][2]]; noneed = [a for a in removed if L[a][0] <= L[a][2]]
    addhelp = [a for a in added if L[a][2] > L[a][0]]; addhurt = [a for a in added if L[a][0] > L[a][2]]; addneu = [a for a in added if L[a][0] == L[a][2]]
    abl += (f"Removing a component is harmful on balance for {nl(need)}" if need else "No removal is harmful on balance")
    abl += (f", but not for {nl(noneed)}, which means that the corresponding component is not clearly needed on this suite. " if noneed else ". ")
    abl += ("Among the added components, " + "; ".join(x for x in [
        f"{nl(addhurt)} make{'s' if len(addhurt) == 1 else ''} the method worse on balance" if addhurt else "",
        f"{nl(addneu)} make{'s' if len(addneu) == 1 else ''} no net difference" if addneu else "",
        f"{nl(addhelp)} improve{'s' if len(addhelp) == 1 else ''} it on balance" if addhelp else ""] if x) + ". ")
    ac, ag = L["adaptive-count"], L["adaptive-gain"]
    abl += ("The two credit rules for the adaptive composition behave alike: neither the success-rate credit "
            f"({ac[0]} worse, {ac[1]} equivalent, {ac[2]} better than the fixed mixture) nor the improvement credit ({ag[0]}, {ag[1]}, {ag[2]}) gives an advantage over equal probabilities that would justify the extra mechanism and its two parameters. "
            "Rewarding the size of the improvement instead of its frequency, which is the usual remedy when an operator that makes many small successful steps attracts too much probability, did not change this result. "
            + ("Since at least one added component improves the method on balance in this table, the simplification is not fully supported and this is discussed in Section 7. " if addhelp else
               "The fixed three-toxin mixture is therefore retained as the method, and the defensive toxin and the adaptive composition are reported as negative results. "))

    # ------------------------------------------------ sensitivity
    tab_sens, Sv = variant_table(D, "sens", "default", "Table 12. Sensitivity of CSNO to its parameters on 12 CEC2017 functions with D = 10 (F1, F3, F5, F7, F10, F12, F15, F18, F21, F24, F27, F30; 30 runs; 100,000 evaluations). One parameter is changed at a time; the default is N = 30, elite fraction 0.2, c = 0.1. Ranks are computed among the eight settings.", False)
    sl = [(a,) + wtl(Sv, a) for a in Sv["algs"][1:]]
    clear = [a for a, w, t, l in sl if l - w >= 3]; clear_w = [a for a, w, t, l in sl if w - l >= 3]
    small = [a for a, w, t, l in sl if abs(l - w) < 3]
    sens = ("The three parameters of CSNO were varied one at a time on twelve functions that cover the four categories of the suite: population size $N \\in \\{20, 50, 100\\}$, elite fraction $\\in \\{0.1, 0.4\\}$ and learning rate $c \\in \\{0.05, 0.30\\}$. "
            f"Table 12 gives the mean rank of each setting. The default is placed {ordinal(pos(Sv))} of eight (mean rank {Sv['avg_rank'][0]:.2f}); the best mean rank belongs to {Sv['algs'][int(np.argmin(Sv['avg_rank']))]} "
            f"({Sv['avg_rank'].min():.2f}) and the worst to {Sv['algs'][int(np.argmax(Sv['avg_rank']))]} ({Sv['avg_rank'].max():.2f}). Significant differences against the default on the twelve functions "
            "(+/=/-, '+' meaning that the default is better): " + ", ".join(f"{a}: {w}/{t}/{l}" for a, w, t, l in sl) + ". ")
    if clear:
        sens += (f"{nl(clear)} {'is' if len(clear) == 1 else 'are'} significantly better than the default on at least three more functions than {'it is' if len(clear) == 1 else 'they are'} worse. "
                 "For this budget a population larger than 30 is therefore the better choice; the comparison at $N = 100$ is given in Section 5.6. ")
    if clear_w:
        sens += f"{nl(clear_w)} {'is' if len(clear_w) == 1 else 'are'} clearly worse than the default. "
    if small:
        sens += f"For {nl(small)} the difference from the default is limited to at most two functions. "

    # ------------------------------------------------ time
    ttab, times = A.table_time(D, NEW, "Table 13. Mean wall-clock time per run in seconds on the CEC2017 suite (D = 10, 100,000 function evaluations).")
    fastest = min(times, key=times.get)
    time_txt = (f"Table 13 lists the mean time per run on CEC2017 with $D = 10$. CSNO needs {times[NEW]:.3f} s per run of 100,000 evaluations, compared with {times[fastest]:.3f} s for the fastest algorithm ({fastest}). "
                "The times were measured while several runs were executing in parallel on the same machine, with vectorised NumPy implementations of all algorithms; they depend on the machine and indicate the order of magnitude of the overhead only.")

    # ------------------------------------------------ engineering
    eng = A.eng_design(D, NEW); algs = [NEW] + A.REF
    lab = {"Spring": "tension/compression spring", "Vessel": "pressure vessel", "Beam": "welded beam"}
    es = ""; same_all = []
    for pn in ("Spring", "Vessel", "Beam"):
        fin = {a: D["eng"]["res"][(pn, a)]["finals"] for a in algs}
        means = np.array([fin[a].mean() for a in algs]); best0 = fin[NEW].min()
        rk = int(stats.rankdata([float(f"{m:.6E}") for m in means], method="min")[0])
        same = [a for a in A.REF if abs(fin[a].min() - best0) <= 1e-4 * abs(best0)]
        same_all.append(set(same))
        es += (f"For the {lab[pn]} problem the best cost found by CSNO is {eng[pn]['cost']:.6g} and its mean over 30 runs is {means[0]:.6g} "
               + ("(the best mean of the eight algorithms). " if rk == 1 else f"(the {ordinal(rk)} best mean; lowest: {algs[int(np.argmin(means))]}, {means.min():.6g}). ")
               + f"Its final solution is feasible in {eng[pn]['nfeas']} of the 30 runs. "
               + (f"{nl(same)} reach{'es' if len(same) == 1 else ''} the same best cost to four significant digits. " if same else "No reference algorithm reaches the same best cost. "))
    common = [a for a in A.REF if all(a in s for s in same_all)]
    es += ("These three problems are small, and the best values found coincide with those reported widely in the literature. "
           + (f"{nl(common)} reach{'es' if len(common) == 1 else ''} them on all three problems as well, so the problems confirm that CSNO handles simple constraints through a penalty but they do not discriminate between the better algorithms. " if common else
              "They confirm that CSNO handles simple constraints through a penalty. "))
    erows = [["Spring", "d, D, N", ", ".join(f"{v:.6f}" for v in eng["Spring"]["x"]), f"{eng['Spring']['cost']:.7f}", f"{eng['Spring']['g'].max():.2E}"],
             ["Vessel", "Ts, Th, R, L", ", ".join(f"{v:.6f}" for v in eng["Vessel"]["x"]), f"{eng['Vessel']['cost']:.4f}", f"{eng['Vessel']['g'].max():.2E}"],
             ["Beam", "h, l, t, b", ", ".join(f"{v:.6f}" for v in eng["Beam"]["x"]), f"{eng['Beam']['cost']:.7f}", f"{eng['Beam']['g'].max():.2E}"]]
    tab_design = A.md_table(["Problem", "Variables", "Best design found by CSNO", "Cost", "Largest constraint value"], erows,
                            "Table 15. Best designs found by CSNO. A design is feasible when the largest constraint value is not positive.")

    # ------------------------------------------------ discussion, abstract, conclusion
    w10, w30 = wtl(Se, "SHADE"), wtl(S3, "SHADE")
    H10 = {a: (z, pa) for a, z, p, pa in A.holm_posthoc(Se)}; H30 = {a: (z, pa) for a, z, p, pa in A.holm_posthoc(S3)}
    sigb10 = [a for a in A.REF if H10[a][1] < 0.05 and H10[a][0] > 0]; sigb30 = [a for a in A.REF if H30[a][1] < 0.05 and H30[a][0] > 0]
    sigboth = [a for a in A.REF if a in sigb10 and a in sigb30]
    fv = L["first-version"]
    disc = (f"CSNO is ranked {ordinal(pos(Se))} of eight on CEC2017 with $D = 10$ and {ordinal(pos(S3))} with $D = 30$, and {ordinal(pos(Sc))} on the classical functions. After the Holm adjustment it is significantly better than "
            f"{nl(sigb10)} with $D = 10$ and than {nl(sigb30)} with $D = 30$, and it is {shade_phrase} (Table 9). "
            f"Function by function, its record against SHADE is {w10[0]} wins, {w10[1]} ties and {w10[2]} losses with $D = 10$ and {w30[0]}, {w30[1]} and {w30[2]} with $D = 30$ at $N = 30$, "
            f"and {a10[0]}, {a10[1]}, {a10[2]} and {a30[0]}, {a30[1]}, {a30[2]} at $N = 100$ (Table 10). "
            "SHADE dates from 2013 and has since been improved upon by several variants that are not included here, so these results place CSNO at the level of a well-established adaptive differential evolution "
            "and do not by themselves show an advance over the current state of the art. The difference between the classical and the CEC2017 rankings is explained to a large extent by the position of the optimum (Section 5.1).\n\n"
            "*Development history.* The method reported here is a simplification of a first version that had four toxins and an adaptive composition. An ablation study of that version showed that the variant with fixed probabilities "
            "and the variant without the defensive toxin were each significantly better than the full method on more functions than they were worse. We first tested the hypothesis that the adaptive rule failed because it rewarded "
            "the frequency of success instead of its size, by replacing the success-rate credit with an improvement credit; this did not help. The two components were then removed. "
            f"In the ablation study of the present version (Table 11) the first version is significantly worse than the present method on {fv[0]} functions and better on {fv[2]}. "
            "This revision was decided on the CEC2017 functions with $D = 10$ only; the results on the classical functions, on CEC2017 with $D = 30$ and on the design problems were not used to make it, "
            "although the first version had been run on them before.\n\n"
            "In terms of mechanism, what remains is a differential evolution with three trial-vector generation strategies used with equal probability, one of which (the contracting net) is not a difference-vector mutation, "
            "and with the success-weighted adaptation of $F$ and $CR$ known from JADE and SHADE but with a single memory cell and no external archive. The cone snail supplies the motivation and the vocabulary; the performance does not depend on it.\n\n"
            "The study has the following limitations.\n\n"
            "- Dimensions above 30 were not examined.\n"
            "- The design of CSNO and its default parameters were fixed using CEC2017 with $D = 10$ (see the development history), so the results on that suite are optimistic; the results with $D = 30$ are the cleaner test. The reference algorithms were run with their standard settings without tuning.\n"
            "- SHADE was run with a short memory and a fixed p (Section 4), not with the exact settings of its original description.\n"
            "- The reference set does not include recent competition winners (for example L-SHADE variants, IMODE or CMA-ES variants).\n"
            "- All statistics are based on 30 runs; the per-function Wilcoxon tests are not corrected for multiplicity.\n"
            "- The sensitivity analysis varies one parameter at a time on twelve functions with $D = 10$; interactions between parameters were not studied.\n"
            "- The engineering problems are small, are solved with a simple static penalty and do not discriminate between the better algorithms.\n"
            "- The biological description motivates the operators but is not a quantitative model of the animal.")
    fm10, fmed10 = len(firsts(Se, "ranks")), len(firsts(Se, "mranks"))
    abstract = ("This paper proposes the Cone Snail Optimizer (CSNO), a population-based metaheuristic for continuous optimization motivated by the venom of predatory cone snails (*Conus* spp.). "
                "Three variation operators represent three hunting strategies (a harpoon strike on an elite solution, a net that contracts around the elite centroid, and a lure that draws solutions from elsewhere in the population) "
                "and are applied with equal probability, while the step size and the crossover rate are adapted from the improvements that they produce. In mechanism the method is a multi-operator adaptive differential evolution, and this relation is stated explicitly. "
                "CSNO is compared with PSO, DE, GWO, WOA, SCA, HHO and SHADE on 23 classical functions, on the CEC2017 suite with 10 and 30 dimensions and on three constrained design problems, with 30 runs per problem and equal evaluation budgets. "
                f"On CEC2017 its Friedman mean rank is {Se['avg_rank'][0]:.2f} ({ordinal(pos(Se))} of eight) with 10 dimensions and {S3['avg_rank'][0]:.2f} ({ordinal(pos(S3))} of eight) with 30 dimensions; "
                f"with 10 dimensions it has the best mean error on {fm10} functions and the best median on {fmed10}. After Holm-adjusted post-hoc tests CSNO is significantly better than {nl(sigb10)} with 10 dimensions and {nl(sigb30)} with 30 dimensions, "
                f"and {shade_plain}; in per-function Wilcoxon tests its record against SHADE is {w10[0]}/{w10[1]}/{w10[2]} (wins/ties/losses) with 10 dimensions and {w30[0]}/{w30[1]}/{w30[2]} with 30, "
                f"and {a10[0]}/{a10[1]}/{a10[2]} and {a30[0]}/{a30[1]}/{a30[2]} when both use a population of 100. "
                "An ablation study shows that a defensive operator and an adaptive operator-selection rule, both part of an earlier version, do not improve the method and they were removed; these negative results are reported. "
                "A parameter sensitivity study and the complete results, including the functions on which CSNO is outperformed, are given.")
    concl = ("The Cone Snail Optimizer was presented as a set of explicit update rules: three trial-vector strategies used with equal probability and a success-weighted adaptation of the step size and the crossover rate. "
             f"With equal evaluation budgets and a population of 30 it was ranked {ordinal(pos(Se))} of eight algorithms on CEC2017 with 10 dimensions (mean rank {Se['avg_rank'][0]:.2f}), {ordinal(pos(S3))} with 30 dimensions ({S3['avg_rank'][0]:.2f}) "
             f"and {ordinal(pos(Sc))} on the 23 classical functions ({Sc['avg_rank'][0]:.2f}). It was significantly better than {nl(sigboth)} on CEC2017 in both dimensions and {shade_phrase} after correction for multiple comparisons, "
             f"with per-function records against SHADE of {w10[0]}/{w10[1]}/{w10[2]} and {w30[0]}/{w30[1]}/{w30[2]} at $N = 30$ and {a10[0]}/{a10[1]}/{a10[2]} and {a30[0]}/{a30[1]}/{a30[2]} at $N = 100$. "
             "Two components of an earlier version, a defensive operator and an adaptive selection of the operators, were removed after an ablation study showed that they did not help. "
             "Future work should test the method in 50 and 100 dimensions, compare it with recent competition winners, and examine whether a population size that depends on the budget, or its linear reduction, improves it further.")
    params_tab = A.md_table(["Parameter", "Value"], [["Population size N", "30 (100 in Section 5.6)"], ["Toxins", "3, equal probability"], ["Elite fraction", "0.2"], ["Memory learning rate c", "0.1"],
                                                    ["Initial mu_F, mu_CR", "0.5, 0.5"], ["Scale of the Cauchy / normal perturbation in Eq. (2)", "0.1 / 0.1"]],
                            "Table 1. Parameters of CSNO. The same values are used in all experiments unless stated otherwise.")
    ref_tab = A.md_table(["Algorithm", "Settings"], [
        ["PSO [@shami]", "global best; w = 0.7298, c1 = c2 = 1.49618; velocity limited to 20% of the range"],
        ["DE [@bilal; @ahmad]", "rand/1/bin; F = 0.5, CR = 0.9"],
        ["GWO [@makhadmeh]", "a decreases linearly from 2 to 0"],
        ["WOA [@nadimi]", "a decreases linearly from 2 to 0; b = 1"],
        ["SCA [@abualigah]", "a = 2"],
        ["HHO [@alabool]", "default settings; Levy index 1.5"],
        ["SHADE [@tanabe]", "memory size H = 10; p = 0.11; archive size N; N = 30 (N = 100 in Section 5.6)"],
    ], "Table 2. Reference algorithms and their settings. The population size is 30 for all algorithms unless stated otherwise.")
    holm_tab = A.md_table(["Suite", "Algorithm", "Mean rank", "z", "p", "Holm-adjusted p", "Outcome at 0.05"],
                          holm_rows([("Classical", Sc), ("CEC2017, D = 10", Se), ("CEC2017, D = 30", S3)]),
                          f"Table 9. Post-hoc comparison after the Friedman test, with CSNO as control (mean ranks of CSNO: {Sc['avg_rank'][0]:.2f} classical, {Se['avg_rank'][0]:.2f} for D = 10, {S3['avg_rank'][0]:.2f} for D = 30). A positive z means that the reference algorithm has a higher (worse) mean rank than CSNO.")

    md = f"""---
title: "Cone Snail Optimizer: A Three-Toxin Venom-Cocktail Metaheuristic with Success-Based Dose Adaptation for Global Optimization"
---

[Author names, affiliations and corresponding e-mail to be added]

**Abstract.** {abstract}

**Keywords:** metaheuristic; bio-inspired optimization; cone snail; multi-operator differential evolution; parameter adaptation; ablation study; CEC2017

# 1. Introduction

Many problems in engineering and science are posed as the minimisation of a function for which derivatives are unavailable or unreliable and which may be multimodal, non-separable or constrained. Population-based metaheuristics are widely used for such problems because they need only function values. Well-known examples are particle swarm optimization [@shami], differential evolution [@bilal; @ahmad], the grey wolf optimizer [@makhadmeh], the whale optimization algorithm [@nadimi], the sine cosine algorithm [@abualigah] and Harris hawks optimization [@alabool], and new methods continue to appear, for example the slime mould algorithm [@sma] and the hippopotamus optimization algorithm [@hippo]. Such methods are also adapted to discrete and applied problems, for example flexible job-shop scheduling with a hybrid of harmony search and the meerkat clan algorithm [@jawad] and biometric key generation with the crow search algorithm [@crow]. No optimizer can be best on all problems, which leaves room for methods with different search behaviour. At the same time, the rapid growth in the number of nature-inspired algorithms has been criticised, because some proposals differ from earlier methods in vocabulary more than in mechanism [@aranha; @camacho], and because several popular methods owe part of their reported success to benchmark functions whose optimum lies at the centre of the search domain [@kudela]. A new proposal should therefore describe its operators in plain mathematical terms, state how they relate to existing ones, show by ablation that each component is needed, and be tested on shifted and rotated problems against strong reference methods.

This paper takes its metaphor from predatory marine snails of the genus *Conus*. A cone snail does not rely on one toxin: its venom is a mixture of many peptides that act together, and different species use entirely different capture strategies [@ratibou; @yeung; @torres]. We translate this into a population-based optimizer in which three variation operators play the role of three hunting strategies and are used side by side, and in which the dose and the depth of injection are adjusted online from the improvement obtained on the objective function. A search of the literature and of public algorithm libraries carried out in November 2026 found optimizers based on the homing and mating of land snails [@shms] and on the motion of freshwater snails [@fso], and optimizers based on other striking predators such as the archerfish [@archer] and the mantis shrimp [@mantis], but none based on cone snails.

The contributions of the paper are the following.

- A new optimizer, CSNO, is defined by explicit update equations (Section 3), and its relation to multi-operator and adaptive differential evolution is stated (Section 2.2).
- CSNO is evaluated on 23 classical functions, on the CEC2017 suite with 10 and 30 dimensions and on three constrained design problems against seven reference algorithms, among them the adaptive differential evolution SHADE, also with a population of 100, with equal evaluation budgets, 30 runs per problem, per-function Wilcoxon tests and a Friedman test with Holm-adjusted post-hoc comparisons (Sections 4 to 6).
- An ablation study measures the contribution of each operator and of the parameter adaptation, and shows that two further components, a defensive operator and an adaptive selection of the operators, do not improve the method; these negative results and the resulting simplification are reported (Sections 3.5, 5.7 and 7).

The rest of the paper is organised as follows. Section 2 describes the biological background and related algorithms. Section 3 presents the algorithm. Section 4 describes the experimental setup. Section 5 reports the benchmark results and Section 6 the engineering problems. Section 7 discusses the findings and their limitations, and Section 8 concludes.

# 2. Background

## 2.1 Biological inspiration

Cone snails are carnivorous gastropods of tropical seas that feed on worms, on other molluscs or on fish. Prey is caught with a hollow radular tooth that is moved into an extensible proboscis and used like a harpoon and a hypodermic needle; the tooth carries venom into the prey and, in fish hunters, stays attached to the snail so that the paralysed prey can be reeled in. Each species produces a large set of small disulfide-rich peptides, the conotoxins, in a compartmentalised venom gland, and groups of toxins that act towards one physiological end point are known as cabals [@ratibou].

Two observations from this literature are used here. First, the venom is a cocktail whose components act jointly, which suggests a set of complementary variation operators applied side by side and not a single operator. Second, capture strategies differ between species. Hook-and-line hunters strike a single prey with the harpoon. Net hunters such as *Conus geographus* engulf fish with a widely extended, net-like false mouth. They are thought to sedate the fish first by releasing toxins into the water, although this release has not been observed directly [@ratibou]; their venom contains mimetics of insulin and somatostatin that disturb the glucose balance of the prey [@yeung]. The venom of *Conus imperialis* contains small molecules that imitate the mating pheromones of marine worms and evoke mating behaviour in laboratory tests, which suggests that the snail uses them to lure its worm prey [@torres]. Each of these three strategies is mapped to one operator in Section 3. A third observation, that predation-evoked and defence-evoked venoms differ in composition [@ratibou], motivated a defensive operator and an adaptive composition in an earlier version of the method; both were removed after testing (Sections 3.5 and 5.7).

## 2.2 Related algorithms

*Snail-inspired optimizers.* The nearest algorithms in terms of metaphor are the snail homing and mating search [@shms] and the freshwater snail optimizer [@fso]; both model locomotion and social behaviour of non-predatory snails. The former includes a love-dart step, but this belongs to mating; neither contains a model of venom or of prey capture.

*Multi-operator differential evolution.* In terms of mechanism, CSNO belongs to the family of differential evolution algorithms that use several trial-vector generation strategies in one population. This idea has a long history: SaDE was the first to combine several mutation strategies with adaptive parameters in one run [@bajpai], CoDE generates three trial vectors for each individual with different strategies and keeps the best, and EPSDE draws strategies and parameter values from pools and stores the combinations that succeed [@chakraborty]. More recently, IMODE divides the population among several operators and gives more individuals to the operator that currently performs best [@imode], and related work selects the operator by a landscape indicator [@sallamland] or by reinforcement learning [@sallamrl]. The parameter adaptation of CSNO follows JADE and SHADE: its harpoon operator has the form of the current-to-pbest mutation without an archive, and its memories are updated from the successful parameter values, with a Lehmer mean for the step size; both families of parameter control are reviewed and compared by Tanabe and Fukunaga [@tanabe]. Relative to these methods CSNO is deliberately simple: it uses three strategies with fixed equal probabilities, of which one, a contraction around the elite centroid, is not a difference-vector mutation, and it keeps a single memory cell and no external archive.

*Adaptive operator selection.* Choosing online which operator to apply is studied under the name adaptive operator selection, which separates a credit-assignment rule, defining the reward of an operator, from a selection rule, turning rewards into probabilities; Sharma et al. survey and unify the existing choices for both [@sharma], and recent work learns the selection policy by deep reinforcement learning [@tian]. Bajpai et al. note that a credit based on fitness gains can let one strategy collect too much reward early and crowd out the others [@bajpai]. An earlier version of CSNO contained a simple method of this kind (probability matching with a success-rate or an improvement credit). Section 5.7 shows that it did not improve on fixed equal probabilities in our experiments, and it is not part of the final method. We state these relationships explicitly because a new metaphor does not by itself constitute a new algorithm [@aranha; @camacho], and we include SHADE among the reference algorithms so that CSNO can be judged against its closest relative.

# 3. The proposed algorithm
{MODEL}
### 3.6 Pseudo-code and parameters

Algorithm 1 summarises the method and Table 1 lists its parameters. One iteration uses $N$ function evaluations.

```
{PSEUDO}
```

{params_tab}
### 3.7 Computational complexity

Initialisation requires $N$ function evaluations and $O(ND)$ operations. In each iteration the construction of the trial solutions costs $O(ND)$ operations and sorting the population to form the elite set costs $O(N \\log N)$. With a budget of $FE_{{\\max}}$ evaluations of cost $C_f$ each, the total cost is $O(FE_{{\\max}}(D + C_f))$, the same order as that of the reference algorithms used in this study.

# 4. Experimental setup

**Benchmark problems.** Because the ranking of algorithms depends on the chosen benchmark set [@piotrowski], three sets of problems are used. (i) The 23 classical benchmark functions F1-F23 that are widely used for new metaheuristics, for example in [@hippo]: seven unimodal functions (F1-F7) and six multimodal functions (F8-F13) with $D = 30$, and ten multimodal functions of fixed low dimension (F14-F23). (ii) The CEC2017 single-objective suite with $D = 10$ and $D = 30$ and search range $[-100, 100]^D$, in the Python implementation of Tilley [@cec17py]. It contains unimodal (F1, F3), simple multimodal (F4-F10), hybrid (F11-F20) and composition (F21-F30) functions, all shifted and most rotated; F2 is excluded, as is customary, because it was withdrawn from the suite. (iii) Three constrained engineering design problems (Section 6).

**Budgets and repetitions.** Every algorithm is stopped by the number of function evaluations: 15,000 for each classical function and each design problem, and $10{{,}}000 \\times D$ for each CEC2017 function, that is, 100,000 for $D = 10$ and 300,000 for $D = 30$. Each algorithm is run 30 times on each problem with different random seeds. For CEC2017 the error $f(\\mathbf{{x}}) - f^{{*}}$ is reported and errors below 1E-08 are set to zero. For the classical functions the objective value is reported.

**Reference algorithms.** Table 2 lists the seven reference algorithms with their settings, which are common choices in the literature; the cited works describe the algorithms. SHADE is used with a fixed p = 0.11 and a memory of 10 cells, whereas its original description draws p at random for each individual and uses a longer memory; its results here refer to this configuration. All algorithms use a population of 30 in the main experiments; because SHADE is normally run with a larger population, Section 5.6 repeats the comparison of CSNO and SHADE with a population of 100.

{ref_tab}
**Statistical analysis.** Following the guidelines of Carrasco et al. [@carrasco] and LaTorre et al. [@latorre], pairwise comparisons on each function use the two-sided Wilcoxon rank-sum test on the 30 final values at the 0.05 level. The overall comparison on a suite uses the Friedman test on the mean values per function, followed by a post-hoc comparison of CSNO with each reference algorithm with Holm-adjusted p-values. Ranks are assigned on the means at the printed precision, with average ranks for ties; medians are reported alongside the means.

**Implementation.** All algorithms were implemented by the authors in Python with NumPy. The same evaluation counter is used for all algorithms, and the best value found is recorded at 50 equally spaced checkpoints of the budget to produce the convergence curves. Every run is seeded, and the code and the raw results accompany the paper.

# 5. Results on benchmark functions

## 5.1 Classical functions

{suite_paragraph(Sc, 3, "the 23 classical functions", CL_GROUPS)}

{bias_paragraph(Sc)}

{A.table_meanstd(Sc, "Table 3. Results on the 23 classical functions (30 runs, 15,000 function evaluations). The best mean in each row is in bold; ranks are on the mean. The last two rows give the mean rank and the overall position.", NEW)}
## 5.2 CEC2017 with 10 dimensions

{suite_paragraph(Se, 4, "the 29 CEC2017 functions with D = 10", CEC_GROUPS)}

{A.table_meanstd(Se, "Table 4. Error values on the CEC2017 functions with D = 10 (30 runs, 100,000 function evaluations). C1 denotes CEC2017 F1, and so on. The best mean in each row is in bold; ranks are on the mean.", NEW)}
## 5.3 CEC2017 with 30 dimensions

{suite_paragraph(S3, 5, "the 29 CEC2017 functions with D = 30", CEC_GROUPS)}

{A.table_meanstd(S3, "Table 5. Error values on the CEC2017 functions with D = 30 (30 runs, 300,000 function evaluations). The best mean in each row is in bold; ranks are on the mean.", NEW)}
## 5.4 Statistical tests

{wil}

{fr}

{A.table_wilcoxon(Sc, "Table 6. Wilcoxon rank-sum test of CSNO against each reference algorithm on the classical functions: p-value and outcome.", NEW)}
{A.table_wilcoxon(Se, "Table 7. Wilcoxon rank-sum test of CSNO against each reference algorithm on the CEC2017 functions with D = 10: p-value and outcome.", NEW)}
{A.table_wilcoxon(S3, "Table 8. Wilcoxon rank-sum test of CSNO against each reference algorithm on the CEC2017 functions with D = 30: p-value and outcome.", NEW)}
{holm_tab}
![Figure 1. Friedman mean ranks of the eight algorithms on the three benchmark suites.](fig/CSNO_rank.png){{width=6.3in}}

## 5.5 Convergence and distribution of the results

Figure 2 shows the mean best value against the number of function evaluations on six classical functions, and Figures 3 and 4 the mean error on six CEC2017 functions that cover the four categories of the suite, with 10 and 30 dimensions. Figure 5 shows the distribution of the 30 final errors with 10 dimensions. The curves and box plots are drawn from the same runs as the tables.

![Figure 2. Mean convergence curves on six classical functions (30 runs).](fig/CSNO_conv_classical.png){{width=6.3in}}

![Figure 3. Mean convergence curves on six CEC2017 functions, D = 10 (30 runs).](fig/CSNO_conv_cec10.png){{width=6.3in}}

![Figure 4. Mean convergence curves on six CEC2017 functions, D = 30 (30 runs).](fig/CSNO_conv_cec30.png){{width=6.3in}}

![Figure 5. Distribution of the final errors on six CEC2017 functions, D = 10 (30 runs).](fig/CSNO_box_cec10.png){{width=6.3in}}

## 5.6 Population size: CSNO and SHADE with 100 individuals

{pop}

{tab_pop}
## 5.7 Ablation study

{abl}

{tab_abl}
## 5.8 Parameter sensitivity

{sens}

{tab_sens}
## 5.9 Running time

{time_txt}

{ttab}
# 6. Engineering design problems

Three constrained design problems that are common in the literature are solved: the tension/compression spring (three variables, four constraints), the pressure vessel (four variables, four constraints; the two thicknesses are rounded to multiples of 0.0625 in) and the welded beam (four variables, seven constraints) [@kumar]. Constraints are handled by a static penalty: the penalised objective is $f(\\mathbf{{x}}) + 10^{{6}}\\sum_k \\max(0, g_k(\\mathbf{{x}}))^2 + 10^{{3}} n_v$, where $n_v$ is the number of violated constraints. The same penalty, population size (30), budget (15,000 evaluations) and number of runs (30) are used for all algorithms.

{es}Table 14 gives the statistics of the penalised cost and Table 15 the best designs found by CSNO together with the largest constraint value.

{A.table_eng(D, NEW, "Table 14. Statistics of the final penalised cost on the engineering design problems (30 runs).")}
{tab_design}
# 7. Discussion and limitations

{disc}

# 8. Conclusion

{concl}

**Data and code availability.** A standalone Python implementation of CSNO (csno.py), a MATLAB translation (CSNO.m), the code of the reference algorithms and of all experiments, and the raw results of all runs accompany this paper as supplementary material.

**Conflict of interest.** [To be completed by the authors.]

# References

%%REFS%%
"""
    # simple inline values are written as text, so that every viewer shows them
    md = re.sub(r"\$([NDc]) = ([\d.]+)\$", r"*\1* = \2", md)
    md = md.replace(r"$10{,}000 \times D$", "10,000 × *D*").replace("$N$", "*N*").replace("$F$", "*F*").replace("$CR$", "*CR*")
    md, order = W.resolve_citations(md, REFS)
    summary = dict(rank_classical=float(Sc["avg_rank"][0]), pos_classical=pos(Sc), rank_d10=float(Se["avg_rank"][0]), pos_d10=pos(Se), rank_d30=float(S3["avg_rank"][0]), pos_d30=pos(S3),
                   vs_shade_d10=w10, vs_shade_d30=w30, n100_vs_shade100_d10=a10, n100_vs_shade100_d30=a30,
                   ablation={a: dict(rank=float(r), full_vs_variant=(None if j == 0 else wtl(Sa, a))) for j, (a, r) in enumerate(zip(Sa["algs"], Sa["avg_rank"]))},
                   sensitivity={a: float(r) for a, r in zip(Sv["algs"], Sv["avg_rank"])}, n_references=len(order))
    return md, summary


if __name__ == "__main__":
    D = load()
    W.make_reference()
    md, summary = make_md(D)
    mdp = f"{OUT}/{FILE}.md"; out = f"{OUT}/{FILE}.docx"
    open(mdp, "w", encoding="utf-8").write(md)
    r = subprocess.run(["pandoc", mdp, "-o", out, "--reference-doc=ref.docx", "--resource-path=."], capture_output=True, text=True)
    if r.stderr.strip():
        print("PANDOC:", r.stderr[:2000])
    W.postprocess(out)
    json.dump(summary, open("summary_csno.json", "w"), indent=1, default=float)
    print(out)
