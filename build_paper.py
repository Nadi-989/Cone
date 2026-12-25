# -*- coding: utf-8 -*-
"""Build the CSNO paper (.docx) from the raw results: statistics, tables, figures and text."""
import os, re, json, pickle, shutil, subprocess
import numpy as np
from scipy import stats
import analyze as A
import docx_utils as W
from interpret import interpretations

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


def renumber(t):
    """The drafts use the numbers 1 to 15; Tables 3 to 8 are S1 to S6 in the supplement and the others move up."""
    m = {1: "1", 2: "2", 3: "S1", 4: "S2", 5: "S3", 6: "S4", 7: "S5", 8: "S6", 9: "3", 10: "4", 11: "5", 12: "6", 13: "7", 14: "9", 15: "10", 16: "8"}
    return re.sub(r"\bTable(s?) (\d+)( to (\d+))?", lambda x: f"Table{x.group(1)} {m[int(x.group(2))]}" + (f" to {m[int(x.group(4))]}" if x.group(4) else ""), t)


def new(t):
    """Marks text that was added in the last revision; it is red in the *_red.docx version."""
    return f'[{t}]{{custom-style="NewText"}}'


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
    for key, src, base in (("ls10", "lshade", "pop10"), ("ls30", "lshaded30", "pop30")):
        r = dict(D[base]["res"]); r.update(P(f"res_{src}.pkl")["res"])
        D[key] = dict(meta=D[base]["meta"], res=r)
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
    s = (f"On {what} CSNO has an average rank of {S['avg_rank'][0]:.2f} and takes the {ordinal(pos(S))} place among the eight algorithms (Table 9); mean, median and standard deviation for each function are in Table {tabno}. ")
    s += (f"{nl(better)} {'is' if len(better) == 1 else 'are'} placed ahead of it. " if better else "No other algorithm is placed ahead of it. ")
    s += (f"Its mean is the lowest, or shares the lowest printed value, on {len(f_mean)} of {len(S['names'])} functions; for the median the number is {len(f_med)}. "
          "Such counts do not consider whether a difference is significant, which is examined in Section 5.4. Split by category, CSNO has the following mean ranks: ")
    s += "; ".join(f"{gr:.2f} for the {gname} (place {gp}" + (")" if bestalg == "CSNO" else f"; {bestalg} leads with {bestval:.2f})") for gname, gr, gp, bestalg, bestval in group_ranks(S, groups)) + "."
    return s


def bias_paragraph(Sc):
    zero = ["F1", "F2", "F3", "F4", "F6", "F7", "F9", "F10", "F11"]
    zi = [Sc["names"].index(z) for z in zero]; oi = [i for i in range(len(Sc["names"])) if i not in zi]
    zr, orr = Sc["ranks"][zi].mean(0), Sc["ranks"][oi].mean(0)
    t = [Sc["algs"].index(a) for a in ("GWO", "WOA", "HHO")]
    return ("One property of this set has to be kept in mind. Nine functions (F1-F4, F6, F7 and F9-F11) have their optimum at the origin, that is, exactly in the centre of the domain. "
            "An algorithm whose update rules pull the population towards the centre solves such functions easily without being good at others [@kudela]. Kudela tested 90 methods for this bias and found it in GWO, WOA, HHO and SCA, but not in PSO and DE [@kudela23]. "
            "Our data agree with this for the first three. On the nine functions the mean ranks of GWO, WOA and HHO are "
            f"{zr[t[0]]:.2f}, {zr[t[1]]:.2f} and {zr[t[2]]:.2f}, whereas on the remaining 14 functions they are {orr[t[0]]:.2f}, {orr[t[1]]:.2f} and {orr[t[2]]:.2f}. "
            f"SCA, with {zr[Sc['algs'].index('SCA')]:.2f} and {orr[Sc['algs'].index('SCA')]:.2f}, is weak on both groups. "
            f"For CSNO the corresponding figures are {zr[0]:.2f} and {orr[0]:.2f}. The optima of the CEC2017 functions are shifted away from the centre, so these functions give the more reliable comparison.")


def fp(p):
    return f"{p:.3f}" if p >= 0.001 else "< 0.001"


def holm_rows(suites):
    rows = []
    for label, S in suites:
        for a, z, p, padj in A.holm_posthoc(S):
            verdict = "not significant" if padj >= 0.05 else ("CSNO better" if z > 0 else "CSNO worse")
            rows.append([label, a, f"{S['avg_rank'][S['algs'].index(a)]:.2f}", f"{z:+.2f}", fp(p), fp(padj), verdict])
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
CSNO works with a population of $N$ candidate solutions $\mathbf{x}_i \in \mathbb{R}^{D}$, $i = 1,\dots,N$, that stay inside the box $[\mathbf{l}, \mathbf{u}]$; the objective $f$ is to be minimised. At the start the solutions are drawn uniformly from the box,

$$\mathbf{x}_i = \mathbf{l} + \mathbf{r}_i \odot (\mathbf{u} - \mathbf{l}), \qquad \mathbf{r}_i \sim U(0,1)^{D}. \qquad (1)$$

Progress is expressed by the share of the evaluation budget already spent, $\tau = FE / FE_{\max} \in [0,1]$. $r$ denotes a scalar drawn from $U(0,1)$, $\boldsymbol{\varepsilon}$ a vector drawn from $\mathcal{N}(0, \mathbf{I})$, $\odot$ the element-wise product, and $r_1, r_2, r_3$ indices of population members drawn at random and different from $i$.

### 3.1 Dose and injection depth

Two numbers, $\mu_F$ and $\mu_{CR}$, serve as the memory of CSNO and start at 0.5. In each iteration every snail $i$ draws a dose $F_i$ and an injection depth $CR_i$:

$$F_i = \min\{1, \max\{0.05,\ \mu_F + 0.1\,c_i\}\}, \qquad CR_i = \min\{1, \max\{0,\ \mu_{CR} + 0.1\,n_i\}\}, \qquad (2)$$

where $c_i$ is a standard Cauchy variate and $n_i$ a standard normal variate. The elite set $E$ contains the $n_E = \max(2, \mathrm{round}(0.2N))$ best solutions, and $\bar{\mathbf{e}}$ is its centroid.

### 3.2 The three toxins

Each snail applies one of three toxins, chosen with equal probability $1/3$.

*Harpoon strike.* A single target is picked at random from the elite, $\mathbf{e} \in E$:

$$\mathbf{v}_i = \mathbf{x}_i + F_i(\mathbf{e} - \mathbf{x}_i) + F_i(\mathbf{x}_{r_1} - \mathbf{x}_{r_2}). \qquad (3)$$

*Net engulfment.* The net is centred on the elite. It is wide open at first and closes as $\tau$ grows; at the same time a difference vector becomes more important, so that movement does not stop when the net is closed:

$$\mathbf{v}_i = \bar{\mathbf{e}} + (1-\tau)\,\boldsymbol{\varepsilon} \odot (\mathbf{x}_i - \bar{\mathbf{e}}) + \tau F_i(\mathbf{x}_{r_1} - \mathbf{x}_{r_2}). \qquad (4)$$

*Chemical lure.* The new position is built from three other members of the population and does not depend on where the snail is:

$$\mathbf{v}_i = \mathbf{x}_{r_1} + F_i(\mathbf{x}_{r_2} - \mathbf{x}_{r_3}). \qquad (5)$$

### 3.3 Envenomation and selection

Only some coordinates are affected by the venom. The trial solution inherits coordinate $j$ from $\mathbf{v}_i$ with probability $CR_i$; to rule out an exact copy of the parent, a random coordinate $j_{rand}$ is inherited in any case:

$$u_{ij} = \begin{cases} v_{ij}, & \text{if } r_{ij} < CR_i \text{ or } j = j_{rand},\\ x_{ij}, & \text{otherwise.}\end{cases} \qquad (6)$$

If a coordinate falls outside the box, it is reset to the midpoint between the parent and the bound that was crossed, $u_{ij} = (l_j + x_{ij})/2$ or $u_{ij} = (u_j + x_{ij})/2$. The trial solution replaces the parent unless it is worse:

$$\mathbf{x}_i \leftarrow \mathbf{u}_i \quad \text{if } f(\mathbf{u}_i) \le f(\mathbf{x}_i). \qquad (7)$$

### 3.4 Adaptation of dose and depth

Denote by $S$ the snails whose trial solution was strictly better than the parent in the current iteration, by $\Delta_s = f(\mathbf{x}_s) - f(\mathbf{u}_s)$ their gains and $w_s = \Delta_s / \sum_{q \in S}\Delta_q$. Both memories are shifted towards the parameter values of these snails. Larger improvements count more, and the learning rate is $c = 0.1$:

$$\mu_F \leftarrow (1-c)\mu_F + c\,\frac{\sum_{s \in S} w_s F_s^2}{\sum_{s \in S} w_s F_s}, \qquad \mu_{CR} \leftarrow (1-c)\mu_{CR} + c \sum_{s \in S} w_s CR_s. \qquad (8)$$

### 3.5 Components that were examined and not retained

The first version of CSNO had two more components. The final method does not contain them, but Section 5.7 evaluates them, so their definitions are given here.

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
    A.write_pvalues(D, [("classical", "classical", Sc), ("cec2017_d10", "cec", Se), ("cec2017_d30", "d30", S3)], "pvalues.csv")
    A.fig_rank([(Sc, "23 classical functions"), (Se, "CEC2017, D = 10"), (S3, "CEC2017, D = 30")], NEW, "fig/CSNO_rank.png")
    A.fig_conv(D, "classical", NEW, ["F1", "F5", "F8", "F9", "F12", "F21"], "fig/CSNO_conv_classical.png")
    A.fig_conv(D, "cec", NEW, six, "fig/CSNO_conv_cec10.png")
    A.fig_conv(D, "d30", NEW, six, "fig/CSNO_conv_cec30.png")
    A.fig_box(D, "cec", NEW, six, "fig/CSNO_box_cec10.png")

    # ------------------------------------------------ pairwise and overall tests
    wil = ("Tables 6 to 8, one for each suite, compare CSNO with every other algorithm function by function; the totals are the +/=/− columns of Table 9. With 30 runs on each side the p-value has a lower limit that is reached as soon as the two samples do not overlap, so it cannot show how large a clear difference is. "
           "The tables therefore give the effect size A defined in Section 4 together with the outcome of the Wilcoxon test, and the p-values themselves are in the file pvalues.csv of the repository. "
           "No correction for multiple testing is applied to single functions. Some of the many outcomes will be significant by chance, and the totals are therefore more meaningful than any individual one.")
    assert max(S["friedman"][1] for S in (Sc, Se, S3)) < 0.001
    fr = ("Whole suites are compared with the Friedman test. Equal performance is rejected in all three cases with p < 0.001 "
          f"(chi-square = {Sc['friedman'][0]:.2f} for the classical functions, {Se['friedman'][0]:.2f} for CEC2017 with D = 10 and {S3['friedman'][0]:.2f} with D = 30). "
          "The p columns of Table 9 then compare the average rank of CSNO with that of each other algorithm; the z-values are in Table S7. ")

    def holm_sent(label, S):
        H = A.holm_posthoc(S)
        b = [a for a, z, p, pa in H if pa < 0.05 and z > 0]; w = [a for a, z, p, pa in H if pa < 0.05 and z < 0]; n = [a for a, z, p, pa in H if pa >= 0.05]
        return (f"For {label}, the adjusted p-value falls below 0.05 in favour of CSNO against {nl(b)}" + (f" and to its disadvantage against {nl(w)}" if w else "") + f", whereas no difference can be shown for {nl(n)}. ")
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
    pop = ("A population of 30 is small for SHADE, and Section 5.8 will show that it is also small for CSNO at a budget of $10{,}000 \\times D$. A comparison at this size alone could put SHADE at a disadvantage. Both algorithms were therefore run again on CEC2017 with 100 individuals and unchanged budgets; "
           "the resulting configurations are called CSNO-100 and SHADE-100. Table 10 compares them with the two original ones. "
           f"With $D = 10$, the larger population is significantly better than the smaller one on {c10[0]} functions and worse on {c10[2]} for CSNO, and better on {s10[0]} and worse on {s10[2]} for SHADE. "
           f"With $D = 30$ the corresponding figures are {c30[0]} and {c30[2]} for CSNO and {s30[0]} and {s30[2]} for SHADE. "
           f"The record of CSNO against SHADE (wins/ties/losses) is {b10[0]}/{b10[1]}/{b10[2]} with $N = 30$ and {a10[0]}/{a10[1]}/{a10[2]} with $N = 100$ for $D = 10$, "
           f"and {b30[0]}/{b30[1]}/{b30[2]} with $N = 30$ and {a30[0]}/{a30[1]}/{a30[2]} with $N = 100$ for $D = 30$. ")
    verdict = [(lab, "ahead" if x[0] > x[2] else "behind" if x[0] < x[2] else "level")
               for lab, x in (("D = 10 with N = 30", b10), ("D = 10 with N = 100", a10), ("D = 30 with N = 30", b30), ("D = 30 with N = 100", a30))]
    ahead = [l for l, v in verdict if v == "ahead"]; behind = [l for l, v in verdict if v == "behind"]; level = [l for l, v in verdict if v == "level"]
    pop += ("In terms of these counts CSNO is "
            + "; ".join(x for x in [f"ahead of SHADE for {nl(ahead)}" if ahead else "", f"behind SHADE for {nl(behind)}" if behind else "", f"level with SHADE for {nl(level)}" if level else ""] if x) + ". ")

    # ------------------------------------------------ L-SHADE
    LS = {k: A.suite_stats(D, k, "L-SHADE", REF=["CSNO", "CSNO-100", "SHADE", "SHADE-100"]) for k in ("ls10", "ls30")}
    inv = lambda k, a: wtl(LS[k], a)[::-1]                       # seen from algorithm a: better / equivalent / worse
    eff = lambda k, a: 1 - float(np.median(A.effects(D, k, LS[k], a)))
    lsrank = lambda k, a: LS[k]["avg_rank"][LS[k]["algs"].index(a)]
    lsrows = []
    for a in ("CSNO", "CSNO-100", "SHADE", "SHADE-100", "L-SHADE"):
        row = [a]
        for k in ("ls10", "ls30"):
            row += [f"{lsrank(k, a):.2f}"] + (["", ""] if a == "L-SHADE" else ["{} / {} / {}".format(*inv(k, a)), f"{eff(k, a):.2f}"])
        lsrows.append([new(c) if c else "" for c in row])
    tab_ls = A.md_table([new(c) for c in ("Algorithm", "D = 10: rank", "D = 10: + / = / −", "D = 10: median A", "D = 30: rank", "D = 30: + / = / −", "D = 30: median A")], lsrows,
                        new("Table 16. Comparison with L-SHADE on the 29 CEC2017 functions. Rank: average rank among the five configurations. + / = / −: number of functions on which the algorithm of the line is significantly better than, equivalent to or significantly worse than L-SHADE. A: effect size of the algorithm of the line against L-SHADE; values below 0.5 are in favour of L-SHADE."))
    trip = lambda t: "{}/{}/{}".format(*t)
    lc10, lc30, ln10, ln30 = inv("ls10", "CSNO"), inv("ls30", "CSNO"), inv("ls10", "CSNO-100"), inv("ls30", "CSNO-100")
    assert lc30[2] > 20 and ln30[2] > 20 and lc10[2] > lc10[0], "the text on L-SHADE was written for the complete experiment"
    ls_setup = new("The successor of SHADE, L-SHADE, is compared separately in Section 5.10.")
    ls_text = new("SHADE was later extended to L-SHADE, which starts with a large population and reduces it linearly during the run. To see where CSNO stands relative to this stronger method, L-SHADE was run on CEC2017 with the same budgets and 30 runs. "
                  "Its published settings were used: an initial population of 18 *D*, a final population of 4, a memory of 6 cells, p = 0.11, an archive of 2.6 times the population size and the terminal value for the crossover rate. "
                  "Its parameter control is described in [@tanabe]. The population is thus 180 at the start with *D* = 10 and 540 with *D* = 30, so the comparison is one of complete methods and not of operators at equal population size. Table 16 contains the results, and Table S8 the values for each function.")
    ls_int = new("**Interpretation of Table 16.** L-SHADE is the better algorithm. "
                 f"With *D* = 10 CSNO with 30 individuals is significantly better on none of the functions and worse on {lc10[2]} ({trip(lc10)}). With 100 individuals the two methods are close ({trip(ln10)}, median A = {eff('ls10', 'CSNO-100'):.2f}): CSNO-100 is ahead on eight functions, among them F5, F8, F12, F13 and F18, and L-SHADE on ten. "
                 f"With *D* = 30 the result is clear. L-SHADE is significantly better on {lc30[2]} functions against CSNO ({trip(lc30)}) and on {ln30[2]} against CSNO-100 ({trip(ln30)}); the exceptions in favour of CSNO are F4 and, with 100 individuals, F28. "
                 f"SHADE-100 also loses clearly to L-SHADE at this dimension ({trip(inv('ls30', 'SHADE-100'))}), although both use the same mutation and a memory of successful parameters. This suggests that the way in which the population size is chosen and reduced explains a large part of the gap, but the experiment does not isolate this factor. "
                 "The practical conclusion is that CSNO in its present form should not be preferred to L-SHADE on problems of this kind. Whether CSNO gains as much from a linear population reduction as SHADE does is an open question.")
    lsd = []
    for i, n in enumerate(LS["ls10"]["names"]):
        lsd.append([n] + [A.fmt(LS[k][w][i, 0]) for k in ("ls10", "ls30") for w in ("mean", "median", "std")])
    tab_lsd = A.md_table(["Function", "D = 10: mean", "D = 10: median", "D = 10: std", "D = 30: mean", "D = 30: median", "D = 30: std"], lsd, "Table S8. L-SHADE on CEC2017 (30 runs): errors.")

    # ------------------------------------------------ ablation
    tab_abl, Sa = variant_table(D, "abl", "CSNO", "Table 11. Ablation study on the 29 CEC2017 functions with D = 10 (30 runs). Ranks are computed among the nine variants on the mean error; lower is better. The last column counts the functions on which the full method is significantly better (+), equivalent (=) or significantly worse (−) than the variant (Wilcoxon rank-sum test, 0.05 level).", True)
    L = {a: wtl(Sa, a) for a in Sa["algs"][1:]}
    removed = ["no-harpoon", "no-net", "no-lure", "fixed-dose"]; added = ["plus-defence", "adaptive-count", "adaptive-gain", "first-version"]
    ph = lambda a: f"{a} ({L[a][0]} worse than the full method, {L[a][2]} better)"
    abl = ("To find out what each component contributes, CSNO was compared with eight variants of itself. Four of them lack something: one of the three toxins (no-harpoon, no-net, no-lure, the two remaining toxins being used with equal probability) "
           "or the adaptation of dose and depth (fixed-dose, both memories frozen at 0.5). The other four contain components of Section 3.5: the defensive toxin with equal probabilities for four toxins (plus-defence), "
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
            "It could be suspected that a credit based on the success rate favours operators that make many tiny steps. The improvement credit removes this effect, but the result is the same. "
            + ("Since at least one added component improves the method on balance in this table, the simplification is not fully supported and this is discussed in Section 7. " if addhelp else
               "The fixed three-toxin mixture is therefore retained as the method, and the defensive toxin and the adaptive composition are reported as negative results. "))

    # ------------------------------------------------ sensitivity
    tab_sens, Sv = variant_table(D, "sens", "default", "Table 12. Sensitivity of CSNO to its parameters on 12 CEC2017 functions with D = 10 (F1, F3, F5, F7, F10, F12, F15, F18, F21, F24, F27, F30; 30 runs; 100,000 evaluations). One parameter is changed at a time; the default is N = 30, elite fraction 0.2, c = 0.1. Ranks are computed among the eight settings.", False)
    sl = [(a,) + wtl(Sv, a) for a in Sv["algs"][1:]]
    clear = [a for a, w, t, l in sl if l - w >= 3]; clear_w = [a for a, w, t, l in sl if w - l >= 3]
    small = [a for a, w, t, l in sl if abs(l - w) < 3]
    sens = ("Twelve functions from all four categories were used to study the parameters. One parameter was changed at a time while the others kept their default: population size $N \\in \\{20, 50, 100\\}$, elite fraction $\\in \\{0.1, 0.4\\}$ and learning rate $c \\in \\{0.05, 0.30\\}$. "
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
    time_txt = (f"The mean duration of one run on CEC2017 with $D = 10$ is given in Table 13. A run of CSNO with 100,000 evaluations takes {times[NEW]:.3f} s; the shortest time, {times[fastest]:.3f} s, is that of {fastest}. "
                "All algorithms are vectorised with NumPy. Several runs were executed at the same time on the same machine, so the values show orders of magnitude and not exact costs.")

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
    es += ("All three problems are small. "
           + (f"{nl(common)} reach{'es' if len(common) == 1 else ''} the same best cost as CSNO on every one of them. Judged by the best cost alone, the problems therefore do not separate the better algorithms; the means over 30 runs do so only for the pressure vessel. " if common else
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
            "SHADE was published in 2013. What these results support is that CSNO works as well as this established adaptive differential evolution; they do not show progress beyond the present state of the art. "
            + new(f"The comparison with its successor L-SHADE confirms this limit: with $D = 30$ CSNO is significantly better on {lc30[0]} function and worse on {lc30[2]} (Table 16).") + " "
            "The lower position on the classical functions is at least partly a consequence of where their optima lie (Section 5.1).\n\n"
            "*Development history.* CSNO did not reach its present form in one step. The first version had four toxins whose probabilities were adapted during the run. When we removed its parts one at a time, two reduced variants, one with fixed probabilities and one without the defensive toxin, "
            "won more functions against the full version than they lost. Our first explanation was that the adaptive rule counted successes and ignored their size. We therefore replaced the success-rate credit by an improvement credit, but the outcome did not change, and both components were dropped. "
            f"In the ablation study of the present version (Table 11) the first version is significantly worse than the present method on {fv[0]} functions and better on {fv[2]}. "
            "Only the CEC2017 functions with $D = 10$ guided this decision. The other test problems played no part in it, "
            "although we had already seen the results of the first version on them.\n\n"
            "Stripped of its metaphor, CSNO is a differential evolution that mixes three strategies in equal parts and learns $F$ and $CR$ in the manner of JADE and SHADE, with less memory and without an archive. Its least conventional element is the contracting net, "
            "and this is also the element for which the ablation study found no benefit (Table 11). The cone snail was the starting point for the design, but it does not explain the performance.\n\n"
            "The study has the following limitations.\n\n"
            "- Dimensions above 30 were not examined.\n"
            "- The design of CSNO and its default parameters were fixed using CEC2017 with $D = 10$ (see the development history), so the results on that suite are optimistic; the results with $D = 30$ are the cleaner test. The reference algorithms were run with common settings and were not tuned.\n"
            "- SHADE was run with a short memory and a fixed p (Section 4), not with the exact settings of its original description.\n"
            "- " + new("L-SHADE, the only later competition algorithm that was tested, is clearly better than CSNO with $D = 30$. It was run on CEC2017 only.") + " Other competition winners (for example later L-SHADE variants, IMODE or CMA-ES variants) were not included.\n"
            "- All statistics are based on 30 runs; the per-function Wilcoxon tests are not corrected for multiplicity.\n"
            "- The sensitivity analysis varies one parameter at a time on twelve functions with $D = 10$; interactions between parameters were not studied.\n"
            "- The engineering problems are small, are solved with a simple static penalty and, by best cost, do not separate the better algorithms; on the pressure vessel CSNO is less reliable than DE and SHADE.\n"
            "- The biological description motivates the operators but is not a quantitative model of the animal.")
    fm10, fmed10 = len(firsts(Se, "ranks")), len(firsts(Se, "mranks"))
    abstract = ("Cone snails (*Conus* spp.) catch their prey with a mixture of venom components and with strategies that differ between species. This paper uses these strategies as the model for a population-based method for continuous optimization, the Cone Snail Optimizer (CSNO). "
                "Three variation operators represent three hunting strategies (a harpoon strike on an elite solution, a net that contracts around the elite centroid, and a lure that draws solutions from elsewhere in the population) "
                "and are applied with equal probability; the step size and the crossover rate are learned from successful trials. Technically, CSNO is a multi-operator adaptive differential evolution. "
                "CSNO is compared with PSO, DE, GWO, WOA, SCA, HHO and SHADE on 23 classical functions, on the CEC2017 suite with 10 and 30 dimensions and on three constrained design problems, with 30 runs per problem and equal evaluation budgets. "
                f"On CEC2017 its Friedman mean rank is {Se['avg_rank'][0]:.2f} ({ordinal(pos(Se))} of eight) with 10 dimensions and {S3['avg_rank'][0]:.2f} ({ordinal(pos(S3))} of eight) with 30 dimensions; "
                f"with 10 dimensions it has the best mean error on {fm10} functions and the best median on {fmed10}. After Holm-adjusted post-hoc tests CSNO is significantly better than {nl(sigb10)} with 10 dimensions and {nl(sigb30)} with 30 dimensions, "
                f"and {shade_plain}; in per-function Wilcoxon tests its record against SHADE is {w10[0]}/{w10[1]}/{w10[2]} (wins/ties/losses) with 10 dimensions and {w30[0]}/{w30[1]}/{w30[2]} with 30, "
                f"and {a10[0]}/{a10[1]}/{a10[2]} and {a30[0]}/{a30[1]}/{a30[2]} when both use a population of 100. "
                "CSNO is strongest on simple multimodal functions and weakest on some hybrid functions. An ablation study found no benefit from a defensive operator and an adaptive selection of operators that an earlier version contained, and both were removed. "
                + new(f"In an additional comparison on CEC2017, L-SHADE is significantly better than CSNO on {lc10[2]} of 29 functions with 10 dimensions and on {lc30[2]} with 30 dimensions, so CSNO does not reach the level of this stronger method."))
    concl = ("This paper introduced the Cone Snail Optimizer, a multi-operator differential evolution in which three trial-vector strategies are used with equal probability and the step size and crossover rate are learned from successful trials. "
             f"With equal evaluation budgets and a population of 30 it was ranked {ordinal(pos(Se))} of eight algorithms on CEC2017 with 10 dimensions (mean rank {Se['avg_rank'][0]:.2f}), {ordinal(pos(S3))} with 30 dimensions ({S3['avg_rank'][0]:.2f}) "
             f"and {ordinal(pos(Sc))} on the 23 classical functions ({Sc['avg_rank'][0]:.2f}). It was significantly better than {nl(sigboth)} on CEC2017 in both dimensions and {shade_phrase} after correction for multiple comparisons, "
             f"with per-function records against SHADE of {w10[0]}/{w10[1]}/{w10[2]} and {w30[0]}/{w30[1]}/{w30[2]} at $N = 30$ and {a10[0]}/{a10[1]}/{a10[2]} and {a30[0]}/{a30[1]}/{a30[2]} at $N = 100$. "
             "With the larger population the two methods perform alike. The strengths of CSNO are the simple multimodal and, with 30 dimensions, the composition functions; its weaknesses are some hybrid functions and a design problem with discrete variables. A defensive operator and an adaptive selection of the operators, both taken from an earlier version, were removed because an ablation study found no benefit. "
             + new(f"L-SHADE, however, outperforms it, clearly so with 30 dimensions ({trip(lc30)}). A linear reduction of the population size is therefore the most promising next step.") + " Future work should also test the method in 50 and 100 dimensions and against further competition winners.")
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
    def summary_rows():
        rows = []
        for j, a in enumerate(Sc["algs"]):
            row = [f"**{a}**" if j == 0 else a]
            for S in (Sc, Se, S3):
                pl = int(stats.rankdata(S["avg_rank"], method="min")[j])
                row += [f"{S['avg_rank'][j]:.2f} ({pl})"]
                row += ["", ""] if j == 0 else ["{} / {} / {}".format(*wtl(S, a)), fp({x[0]: x[3] for x in A.holm_posthoc(S)}[a])]
            rows.append(row)
        return rows
    sum_tab = A.md_table(["Algorithm"] + [f"{lab}: {c}" for lab in ("Classical", "D = 10", "D = 30") for c in ("rank (place)", "+ / = / −", "p")], summary_rows(),
                         "Table 9. Summary for the 23 classical functions and for the 29 CEC2017 functions with D = 10 and D = 30. Rank: average rank, lower is better, with the place among eight algorithms in parentheses. + / = / −: number of functions on which CSNO is significantly better than, equivalent to or significantly worse than the algorithm of the line. p: Holm-adjusted p-value for the average rank against that of CSNO.")
    holm_tab = A.md_table(["Suite", "Algorithm", "Mean rank", "z", "p", "Holm-adjusted p", "Outcome at 0.05"],
                          holm_rows([("Classical", Sc), ("CEC2017, D = 10", Se), ("CEC2017, D = 30", S3)]),
                          "Table S7. Comparison of the average ranks with CSNO as control. A positive z means that the algorithm has a higher (worse) average rank than CSNO.")
    I = interpretations(D, Sc, Se, S3, P10, P30, Sa, Sv, times, A.holm_posthoc)
    # names are kept in a local file that is not part of the repository
    authors = open("authors.txt", encoding="utf-8").read().strip() if os.path.exists("authors.txt") else "[Author names, affiliations and corresponding e-mail to be added]"
    authors = "\n\n".join(new(x) for x in authors.split("\n") if x.strip())
    md = f"""---
title: "Cone Snail Optimizer: A Three-Toxin Venom-Cocktail Metaheuristic with Success-Based Dose Adaptation for Global Optimization"
---

{authors}

**Abstract.** {abstract}

**Keywords:** metaheuristic; bio-inspired optimization; cone snail; multi-operator differential evolution; parameter adaptation; ablation study; CEC2017

# 1. Introduction

Engineers and scientists often have to minimise a function that can be evaluated but not differentiated, and that has several local minima, interacting variables or constraints. Because they require nothing but function values, population-based metaheuristics have become a common tool in this situation. Particle swarm optimization [@shami] and differential evolution [@bilal; @ahmad] are the oldest of the methods considered in this paper; the grey wolf optimizer [@makhadmeh], the whale optimization algorithm [@nadimi], the sine cosine algorithm [@abualigah] and Harris hawks optimization [@alabool] came later, and the slime mould algorithm [@sma] and the hippopotamus optimization algorithm [@hippo] show that the stream of proposals has not stopped. The same ideas are carried over to discrete and applied tasks: harmony search has been combined with the meerkat clan algorithm to schedule flexible job shops [@jawad], and the crow search algorithm has been used to generate keys from biometric data [@crow].

Since no optimizer is best on every problem, a new search behaviour can still be useful. The field has nevertheless been criticised on two grounds. Some algorithms are new in their vocabulary only and repeat known mechanisms [@aranha; @camacho], and some owe good published results to test functions with the optimum in the middle of the search domain [@kudela]. We take from this criticism four requirements for our own proposal: the operators are written as equations and not as a story, their relation to known operators is declared, each component is tested by removing it, and the evaluation includes shifted and rotated functions as well as a strong adaptive competitor.

The source of the metaphor is a marine predator, the cone snail (genus *Conus*). Its venom contains many peptides that act in combination, and the way in which prey is captured varies greatly from one species to another [@ratibou; @yeung; @torres]. In the optimizer proposed here, three variation operators stand for three of these hunting strategies and work side by side in one population, while the "dose" (step size) and the "depth of injection" (crossover rate) are learned from the improvements achieved. In November 2026 we searched the literature and public algorithm libraries for earlier uses of this animal. We found optimizers inspired by the homing and mating of land snails [@shms], by the movement of freshwater snails [@fso], and by other animals with a fast strike, namely the archerfish [@archer] and the mantis shrimp [@mantis], but none inspired by cone snails.

The paper makes three contributions.

- It defines the Cone Snail Optimizer (CSNO) by explicit equations (Section 3) and places it within multi-operator and adaptive differential evolution (Section 2.2).
- It evaluates CSNO against seven algorithms on 23 classical functions, on CEC2017 with 10 and 30 dimensions and on three constrained design problems. Budgets are equal, every experiment has 30 runs, the comparison with SHADE is repeated with a population of 100, and the statistical analysis covers single functions as well as whole suites (Sections 4 to 6).
- It reports an ablation study in which two components of an earlier version, a defensive operator and an adaptive choice of operators, proved to be of no use. Both were removed, and the negative result is documented (Sections 3.5, 5.7 and 7).

Section 2 gives the biological and algorithmic background, Section 3 the algorithm and Section 4 the experimental design. The results follow in Sections 5 and 6, where every table is accompanied by an interpretation. Section 7 discusses what can and cannot be concluded, and Section 8 closes the paper.

# 2. Background

## 2.1 Biological inspiration

Cone snails live in warm seas and hunt worms, molluscs or fish, depending on the species. Their weapon is a hollow tooth of the radula. It is passed into the proboscis, works like a small harpoon and a hypodermic needle at once, and delivers the venom; fish hunters keep hold of it and use it to pull in the paralysed prey. The venom is made in a compartmentalised gland and consists of numerous short peptides called conotoxins. Conotoxins that serve the same physiological purpose are commonly grouped into so-called cabals [@ratibou].

For the design of an optimizer we use two features of this biology. One is the joint action of the venom components, which suggests several complementary operators in place of a single one. The other is the diversity of capture strategies, from which we take three. In the first, the snail strikes one individual with the harpoon. In the second, known from *Conus geographus*, the snail opens its false mouth like a net and engulfs several fish. It is assumed that toxins released into the water calm the fish beforehand, but direct evidence for this release is lacking [@ratibou]; what has been shown is that the venom contains imitations of insulin and somatostatin that upset the glucose balance of the prey [@yeung]. The third strategy is suggested for *Conus imperialis*: its venom contains small molecules resembling the mating pheromones of marine worms, and these molecules trigger mating behaviour in the laboratory, so that they may serve as a lure [@torres]. Section 3 turns each strategy into one operator.

The literature also reports that venom used for defence differs from venom used for hunting [@ratibou]. This observation inspired a defensive operator and an adaptive venom composition in the first version of our method, which did not survive testing (Sections 3.5 and 5.7).

## 2.2 Related algorithms

*Optimizers inspired by snails.* Two published algorithms are close to ours in theme. The snail homing and mating search [@shms] and the freshwater snail optimizer [@fso] imitate how snails move and interact. The first contains a step named after the love dart, which belongs to mating. Capture of prey and venom play no role in either of them.

*Differential evolution with several operators.* In its mechanism CSNO is a differential evolution algorithm that maintains more than one strategy for generating trial vectors. Such algorithms have been studied for a long time. SaDE introduced the use of several mutation strategies together with adaptive parameters within one run [@bajpai]. CoDE creates three trial vectors per individual, each with another strategy, and retains the best of them; EPSDE assigns strategies and parameter values from pools and remembers the pairs that were successful [@chakraborty]. In IMODE the operators compete for a share of the population, and the most successful one receives the largest share [@imode]. Other authors base the choice on an indicator of the fitness landscape [@sallamland] or on reinforcement learning [@sallamrl].

The way in which CSNO learns its parameters comes from JADE and SHADE. The harpoon operator equals the current-to-pbest mutation without an archive, and the memories are updated from successful parameter values, using a Lehmer mean for the step size. Tanabe and Fukunaga review and benchmark these and other parameter control methods [@tanabe]. CSNO is simpler than the methods named above in three respects: its three strategies have fixed and equal probabilities, it has one memory cell for each parameter, and it has no archive. One of its strategies, the contraction around the elite centroid, is not built from difference vectors alone.

*Adaptive operator selection.* The question of which operator to apply next has a literature of its own. A selection method of this kind needs a rule that assigns credit to the operators and a rule that converts credit into probabilities; Sharma et al. collect the known variants of both in one framework [@sharma], and Tian et al. replace the rules by a policy learned with deep reinforcement learning [@tian]. Bajpai et al. point to a weakness of credits based on fitness gains, namely that one strategy may collect most of the reward early and displace the rest [@bajpai]. The first version of CSNO used probability matching with two kinds of credit. In our experiments neither was better than equal probabilities (Section 5.7), and the final method does without them.

These relations are stated in detail because a metaphor alone does not make an algorithm new [@aranha; @camacho]. For the same reason SHADE, the closest relative of CSNO, is among the reference algorithms.

# 3. The proposed algorithm
{MODEL}
### 3.6 Pseudo-code and parameters

The complete procedure is given in Algorithm 1. It spends $N$ function evaluations per iteration. The parameters and the values used in this paper are listed in Table 1.

```
{PSEUDO}
```

{params_tab}
{I[1]}

### 3.7 Computational complexity

Creating and evaluating the first population takes $O(ND)$ operations and $N$ evaluations. After that, an iteration consists of building $N$ trial solutions, which takes $O(ND)$ operations, and of sorting the population to find the elite, which takes $O(N \\log N)$. If one evaluation costs $C_f$ and the budget is $FE_{{\\max}}$, the total is $O(FE_{{\\max}}(D + C_f))$. The reference algorithms have the same order.

# 4. Experimental setup

**Test problems.** Since the choice of the benchmark set influences which algorithm appears best [@piotrowski], three different sets are used.

- *Classical functions.* This is the set F1-F23 found in many papers on new metaheuristics, for example in [@hippo]. F1-F7 are unimodal and F8-F13 multimodal, all with $D = 30$; F14-F23 are multimodal with a small fixed dimension.
- *CEC2017.* The suite is used with $D = 10$ and $D = 30$ on the domain $[-100, 100]^D$, in the Python implementation of Tilley [@cec17py]. Its functions are shifted, most of them are also rotated, and they fall into four categories: unimodal (F1, F3), simple multimodal (F4-F10), hybrid (F11-F20) and composition (F21-F30). F2 was withdrawn from the suite and is left out here, as in most studies.
- *Design problems.* Three constrained problems from mechanical engineering are described in Section 6.

**Budget and runs.** The only stopping criterion is the number of function evaluations. It is 15,000 for a classical function or a design problem and $10{{,}}000 \\times D$ for a CEC2017 function, which gives 100,000 evaluations for $D = 10$ and 300,000 for $D = 30$. All results are based on 30 runs with different seeds. For every function the mean, the median and the standard deviation are recorded. Objective values are reported for the classical functions and errors $f(\\mathbf{{x}}) - f^{{*}}$ for CEC2017, where an error below 1E-08 counts as zero.

**Reference algorithms.** CSNO is compared with the seven algorithms of Table 2; the cited works describe them, and the settings are common choices. Our SHADE differs from its original description in two points: p is fixed at 0.11 and not drawn anew for each individual, and the memory has 10 cells and is thus shorter. All statements about SHADE in this paper refer to this configuration. The population size is 30 throughout, with one exception. SHADE is usually run with more individuals, and Section 5.6 therefore repeats its comparison with CSNO at a population of 100. {ls_setup}

{ref_tab}
{I[2]}

**Statistics.** The analysis follows published recommendations for this field [@carrasco; @latorre]. For a single function, the 30 final values of two algorithms are compared with the two-sided Wilcoxon rank-sum test at the 0.05 level. The size of a difference is expressed by the effect size A, also known as the Vargha-Delaney measure: the proportion of all 30 × 30 pairs of runs in which CSNO has the lower value, with ties counted as one half. A = 1 means that every run of CSNO is better than every run of the other algorithm, A = 0.5 that neither is preferable, and A = 0 that every run is worse. For a whole suite, the Friedman test is applied to the mean values, and CSNO is then compared with every other algorithm using p-values adjusted by the method of Holm. The ranks are based on the means as printed in Tables 3 to 5, and equal values share the average rank. Because a mean can be dominated by one bad run, medians are given as well.

**Software.** We wrote all algorithms in Python with NumPy. They share one evaluation counter, which also stores the best value at 50 equally spaced points of the budget for the convergence curves. Every run has a fixed seed, and the code and the raw results are publicly available (see Data availability).

# 5. Results on benchmark functions

The complete results of 81 function and dimension combinations fill many pages of numbers. The paper therefore contains one summary, Table 9, and the values for every single function are given in Tables 3 to 8, which are part of the supplementary material and of the public repository. Table 9 combines three views of each suite: the average rank and the resulting place, the number of functions on which CSNO is significantly better, equivalent or significantly worse (+/=/−), and the Holm-adjusted p-value of the comparison of the average ranks.

{sum_tab}
{I[9]}

## 5.1 Classical functions

{suite_paragraph(Sc, 3, "the 23 classical functions", CL_GROUPS)}

{bias_paragraph(Sc)}

{I[3]}

## 5.2 CEC2017 with 10 dimensions

{suite_paragraph(Se, 4, "the 29 CEC2017 functions with D = 10", CEC_GROUPS)}

{I[4]}

## 5.3 CEC2017 with 30 dimensions

{suite_paragraph(S3, 5, "the 29 CEC2017 functions with D = 30", CEC_GROUPS)}

{I[5]}

## 5.4 Statistical tests

{wil}

{I[6]}

{I[7]}

{I[8]}

{fr}


![Figure 1. Friedman mean ranks of the eight algorithms on the three benchmark suites.](fig/CSNO_rank.png){{width=6.3in}}

## 5.5 Convergence and distribution of the results

The tables show only the final values. How the algorithms arrive there can be seen in Figure 2 for six classical functions and in Figures 3 and 4 for six CEC2017 functions, chosen from all four categories, with 10 and 30 dimensions. The spread of the final errors with 10 dimensions is shown in Figure 5. All figures use the same runs as the tables.

![Figure 2. Mean convergence curves on six classical functions (30 runs).](fig/CSNO_conv_classical.png){{width=6.3in}}

![Figure 3. Mean convergence curves on six CEC2017 functions, D = 10 (30 runs).](fig/CSNO_conv_cec10.png){{width=6.3in}}

![Figure 4. Mean convergence curves on six CEC2017 functions, D = 30 (30 runs).](fig/CSNO_conv_cec30.png){{width=6.3in}}

![Figure 5. Distribution of the final errors on six CEC2017 functions, D = 10 (30 runs).](fig/CSNO_box_cec10.png){{width=6.3in}}

## 5.6 Population size: CSNO and SHADE with 100 individuals

{pop}

{tab_pop}
{I[10]}

## 5.7 Ablation study

{abl}

{tab_abl}
{I[11]}

## 5.8 Parameter sensitivity

{sens}

{tab_sens}
{I[12]}

## 5.9 Running time

{time_txt}

{ttab}
{I[13]}

## [5.10 Comparison with L-SHADE]{{custom-style="NewText"}}

{ls_text}

{tab_ls}
{ls_int}

# 6. Engineering design problems

The last experiment concerns constraints. Three design problems that also belong to a published collection of real-world constrained problems [@kumar] are solved: the tension/compression spring (three variables, four constraints), the pressure vessel (four variables, four constraints; the two thicknesses are rounded to multiples of 0.0625 in) and the welded beam (four variables, seven constraints). A static penalty turns each of them into an unconstrained problem with the objective $f(\\mathbf{{x}}) + 10^{{6}}\\sum_k \\max(0, g_k(\\mathbf{{x}}))^2 + 10^{{3}} n_v$, where $n_v$ is the number of violated constraints. Penalty, population size (30), budget (15,000 evaluations) and number of runs (30) are the same for all algorithms. Table 14 gives the statistics of the final penalised cost and Table 15 the best designs of CSNO.

{es}

{A.table_eng(D, NEW, "Table 14. Statistics of the final penalised cost on the engineering design problems (30 runs).")}
{I[14]}

{tab_design}
{I[15]}

# 7. Discussion and limitations

{disc}

# 8. Conclusion

{concl}

**Data availability.** The source code of CSNO in Python and MATLAB, the code of the reference algorithms and of all experiments, and the raw and summarised results of all runs are openly available in the GitHub repository at <https://github.com/Nadi-989/Cone>. Tables 3 to 8 and S7 with the results for every function are provided there and in the supplementary material. The CEC2017 functions were computed with the public package cec2017-py [@cec17py]. No other data were used.

**Acknowledgment.** The authors would like to thank Mustansiriyah University (<https://www.uomustansiriyah.edu.iq>), Baghdad, Iraq, for its support in the present work.

**Conflict of interest.** [To be completed by the authors.]

# References

%%REFS%%
"""
    # simple inline values are written as text, so that every viewer shows them
    md = re.sub(r"\$([NDc]) = ([\d.]+)\$", r"*\1* = \2", md)
    md = md.replace(r"$10{,}000 \times D$", "10,000 × *D*").replace("$N$", "*N*").replace("$F$", "*F*").replace("$CR$", "*CR*")
    A.write_summary([("classical", Sc), ("cec2017_d10", Se), ("cec2017_d30", S3)], "results_summary.csv")
    supp = ("---\ntitle: \"Supplementary material: Cone Snail Optimizer\"\n---\n\n"
            "This file contains the results for every single function that are summarised in Table 9 of the paper. All values are based on 30 runs. C1 stands for function F1 of the CEC2017 suite, C3 for F3, and so on. The same data are available as results_summary.csv and pvalues.csv in the repository https://github.com/Nadi-989/Cone.\n\n"
            + A.table_meanstd(Sc, "Table 3. Classical functions, 15,000 evaluations: objective values and ranks. Bold marks the lowest mean.", NEW)
            + A.table_meanstd(Se, "Table 4. CEC2017 in 10 dimensions, 100,000 evaluations: errors and ranks. Bold marks the lowest mean.", NEW)
            + A.table_meanstd(S3, "Table 5. CEC2017 in 30 dimensions, 300,000 evaluations: errors and ranks. Bold marks the lowest mean.", NEW)
            + A.table_effect(D, "classical", Sc, "Table 6. Classical functions: effect size A (proportion of pairs of runs in which CSNO is better) and outcome of the Wilcoxon test (+ CSNO significantly better, − significantly worse, = no significant difference).")
            + A.table_effect(D, "cec", Se, "Table 7. CEC2017 in 10 dimensions: effect size A and outcome; notation as in Table 6.")
            + A.table_effect(D, "d30", S3, "Table 8. CEC2017 in 30 dimensions: effect size A and outcome; notation as in Table 6.")
            + holm_tab + tab_lsd)
    supp, md = renumber(supp), renumber(md)
    open(f"{OUT}/{FILE}_Supplement.md", "w", encoding="utf-8").write(supp)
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
    for src, dst in ((mdp, out), (f"{OUT}/{FILE}_Supplement.md", f"{OUT}/{FILE}_Supplement.docx")):
        r = subprocess.run(["pandoc", src, "-o", dst, "--reference-doc=ref.docx", "--resource-path=."], capture_output=True, text=True)
        if r.stderr.strip():
            print("PANDOC:", r.stderr[:2000])
        if dst == out:
            shutil.copy(dst, dst.replace(".docx", "_red.docx")); W.postprocess(dst.replace(".docx", "_red.docx"), red=True)
        W.postprocess(dst)
    json.dump(summary, open("summary_csno.json", "w"), indent=1, default=float)
    print(out)
