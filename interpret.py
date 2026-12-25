# -*- coding: utf-8 -*-
"""Interpretation paragraphs that follow the tables. Numbers are read from the statistics; the wording was
written for the complete experiment (30 runs), so nothing is printed when the results differ from it."""
import numpy as np
from analyze import effects


def interpretations(D, Sc, Se, S3, P10, P30, Sa, Sv, times, holm):
    full = (all(D[k]["res"][next(iter(D[k]["res"]))]["finals"].size == 30 for k in ("classical", "cec", "d30", "abl", "sens"))
            and [round(float(S["avg_rank"][0]), 2) for S in (Sc, Se, S3)] == [3.83, 1.98, 1.45])
    keys = range(1, 16)
    if not full:
        return {k: f"[The interpretation of Table {k} was written for the complete 30-run experiment and is omitted here.]" for k in keys}

    def g(S, names, a="CSNO"):
        i = [S["names"].index(n) for n in names]
        return f"{S['ranks'][i, S['algs'].index(a)].mean():.2f}"

    def w(S, names, a="SHADE"):
        o = [S["wil"][a][S["names"].index(n)][1] for n in names]
        return f"{o.count('+')}/{o.count('=')}/{o.count('-')}"

    def v(S, n, a="CSNO", what="mean"):
        return f"{S[what][S['names'].index(n), S['algs'].index(a)]:.2E}"
    F = lambda a, b: [f"F{k}" for k in range(a, b + 1)]
    C = lambda a, b: [f"C{k}" for k in range(a, b + 1)]
    H = {lab: {a: (z, pa) for a, z, p, pa in holm(S)} for lab, S in (("c", Sc), ("10", Se), ("30", S3))}
    ra = dict(zip(Sa["algs"], Sa["avg_rank"])); mm = [Sa["names"].index(n) for n in C(4, 10)]
    comp = [Sa["names"].index(n) for n in C(21, 30)]; hyb = [Sa["names"].index(n) for n in C(11, 20)]
    ar = lambda a, idx: f"{Sa['ranks'][idx, Sa['algs'].index(a)].mean():.2f}"
    r10 = dict(zip(P10["algs"], P10["avg_rank"])); r30 = dict(zip(P30["algs"], P30["avg_rank"]))
    e = lambda pn, a, fn: fn(D["eng"]["res"][(pn, a)]["finals"])
    sd = lambda x: np.std(x, ddof=1)
    pairs = {(round(x[0] / 0.0625), round(x[1] / 0.0625)) for x in D["eng"]["res"][("Vessel", "CSNO")]["xs"]}
    hit = lambda a: int(np.sum(D["eng"]["res"][("Vessel", a)]["finals"] < 6060))
    med = lambda suite, S, a: f"{np.median(effects(D, suite, S, a)):.2f}"
    ef = lambda suite, S, a, n: f"{effects(D, suite, S, a)[S['names'].index(n)]:.2f}"
    T = {}
    T[1] = ("Only three entries of Table 1 are free choices in practice: the population size, the elite fraction and the learning rate. The remaining ones are initial values and noise scales taken over from JADE-type parameter control. "
            "How much the results depend on the three free choices is examined in Table 12.")
    T[2] = ("Table 2 separates the reference methods into three types. PSO and DE keep their coefficients constant; GWO, WOA, SCA and HHO reduce their step size as the budget is spent; SHADE alone learns its parameters during the run, as CSNO does. "
            "SHADE is therefore the closest reference in design, and differences from DE can also come from the learning of the parameters.")
    T[3] = (f"Three different pictures emerge from Table 3. On the unimodal functions CSNO is mediocre (mean rank {g(Sc, F(1, 7))}): it does approach the optimum of F1 and F2, but with 15,000 evaluations it stops far from the values of HHO and WOA, "
            f"and on F3, F4 and F5 the remaining error is large in absolute terms ({v(Sc, 'F3')}, {v(Sc, 'F4')} and {v(Sc, 'F5')}). On all of these except F5 the optimum is at the origin, so the centre-seeking methods also have the advantage described above. "
            f"On the multimodal functions the mean and the median tell different stories. For F10, F12 and F13 the medians of CSNO are {v(Sc, 'F10', what='median')}, {v(Sc, 'F12', what='median')} and {v(Sc, 'F13', what='median')}, while the means are {v(Sc, 'F10')}, {v(Sc, 'F12')} and {v(Sc, 'F13')}: "
            "most runs find the global basin and a minority is trapped, and the minority determines the mean. On the ten low-dimensional functions CSNO has the lowest mean rank of all eight algorithms "
            f"({g(Sc, F(14, 23))}, against {g(Sc, F(14, 23), 'SHADE')} for SHADE and {g(Sc, F(14, 23), 'HHO')} for HHO), so the order seen on the unimodal functions is reversed on problems that are low-dimensional and whose optimum is, with few exceptions, not at the centre of the domain. "
            "The overall fourth place is thus an average of a weak and a strong part and should not be quoted without this distinction.")
    T[4] = (f"Table 4 shows that the suite splits by function type. F1, F3 and F4 are solved to the reporting accuracy by both CSNO and SHADE and do not separate them. The strength of CSNO lies in the simple multimodal functions: on F5, F7, F8 and F10 it is significantly better than SHADE, "
            f"most visibly on F10, where the median error is {v(Se, 'C10', what='median')} against {v(Se, 'C10', 'SHADE', 'median')}. F6 is the exception; CSNO leaves a small residual error ({v(Se, 'C6')}) that SHADE and DE remove. "
            f"The weakness lies in the hybrid functions, where CSNO has no significant win over SHADE and four losses ({w(Se, C(11, 20))}). In these functions groups of variables follow different landscapes, and a method that remembers several parameter settings may cope with this better than one with a single memory cell; "
            f"we did not test this explanation. The composition functions are balanced ({w(Se, C(21, 30))}). On F30 the mean of CSNO ({v(Se, 'C30')}) is about a hundred times its median ({v(Se, 'C30', what='median')}), and the same holds for SHADE, which means that a few failed runs decide the first place on this function; no conclusion should be drawn from it.")
    T[5] = (f"Comparing Table 5 with Table 4 shows what changes when the dimension is tripled. The advantage on the simple multimodal functions grows to {w(S3, C(4, 10))} against SHADE, and the composition functions change from balanced to {w(S3, C(21, 30))}. "
            f"The difficulties also become clearer. On F3 the median of CSNO is {v(S3, 'C3', what='median')} but the mean is {v(S3, 'C3')}, so that some runs had not converged when the budget ended, whereas SHADE solves the function in every run. "
            f"On the hybrid functions F13 and F18 the mean errors of CSNO ({v(S3, 'C13')} and {v(S3, 'C18')}) exceed those of SHADE ({v(S3, 'C13', 'SHADE')} and {v(S3, 'C18', 'SHADE')}) by one to two orders of magnitude. "
            f"The first place in the mean rank ({S3['avg_rank'][0]:.2f}) therefore reflects many moderate gains, not uniform superiority: on nine of its thirteen significant wins the mean error of SHADE is less than 50 per cent larger, whereas the losses on F13 and F18 are far greater. For problems that resemble the hybrid functions SHADE is the safer choice on this evidence.")
    T[6] = (f"The losses in Table 6 are concentrated. All eleven losses against HHO occur on F1 to F11, and the ten losses against GWO fall on the nine functions with the optimum at the origin and on F5. From F12 onwards CSNO is never significantly worse than GWO, WOA or HHO. "
            f"Against SHADE the ten low-dimensional functions are all ties ({w(Sc, F(14, 23))}), and the eight losses come from the 30-dimensional functions. The effect sizes show how clear these losses are: on F4 and F11, for example, A is {ef('classical', Sc, 'SHADE', 'F4')} and {ef('classical', Sc, 'SHADE', 'F11')}. Under a short budget SHADE is thus the faster of the two adaptive methods on this set.")
    T[7] = ("Table 7 divides the reference algorithms into two groups. Against GWO, WOA, SCA, HHO and PSO the outcome is one-sided: in 145 comparisons CSNO loses once, to SCA on F21. Against the two differential evolution methods the outcome is mixed. DE is significantly better on F6, F27 and F29, and SHADE wins as often as it loses. "
            "All wins against SHADE are on simple multimodal and composition functions and none is on a hybrid function, while half of the losses are on hybrid functions. The equal totals thus hide different profiles, and the better choice between the two depends on the type of problem. "
            f"The median effect size tells the same story: it is {med('cec', Se, 'WOA')} against WOA and {med('cec', Se, 'GWO')} against GWO, that is, nearly every run of CSNO is better, but only {med('cec', Se, 'DE')} against DE and {med('cec', Se, 'SHADE')} against SHADE.")
    T[8] = (f"With 30 dimensions (Table 8) CSNO no longer loses to DE on any function, and its only loss against the five other non-adaptive methods is to PSO on F3. Against SHADE the balance moves from 8/13/8 to {w(S3, S3['names'])}. The median of A against SHADE is {med('d30', S3, 'SHADE')}, a moderate advantage, whereas it is {med('d30', S3, 'DE')} against DE. The five losses to SHADE concern two unimodal functions (F1, F3) and three hybrid ones (F12, F13, F18), "
            "which confirms the pattern of Table 5 with a test that is not sensitive to a few extreme runs.")
    T[9] = (f"The two kinds of comparison in Table 9 answer different questions: the counts refer to single functions, the p-values to the average position over a whole suite. Three points stand out. Against GWO, WOA, SCA, HHO and PSO the result on CEC2017 is clear in both dimensions and by both criteria. Against SHADE it is open: the counts are balanced with D = 10 and favourable with D = 30, but the difference in average rank is not significant in either case. The classical functions give a different picture from CEC2017, for reasons discussed in Section 5.1. On the classical functions only the difference from SCA is significant, so the position of CSNO relative to the other six algorithms on that set is not supported statistically. "
            f"On CEC2017 the comparison with DE changes with the dimension: it is not significant with D = 10 (adjusted p = {H['10']['DE'][1]:.2f}) and significant with D = 30 (adjusted p = {H['30']['DE'][1]:.3f}). The z-values for SHADE stay close to zero ({H['10']['SHADE'][0]:+.2f} and {H['30']['SHADE'][0]:+.2f}). "
            "A non-significant result is not proof of equality, because a rank test on 29 functions has limited power, but it does mean that a claim of superiority over SHADE would be unfounded.")
    T[10] = (f"Two conclusions follow from Table 10. First, the larger population is the better setting for both methods, and the gain is greater with D = 30, where neither method becomes significantly worse on any function. Second, the choice of N affects the comparison itself. "
             f"With D = 30 the record of CSNO against SHADE falls from 13/11/5 at N = 30 to 9/12/8 at N = 100, and the best mean rank passes from CSNO to SHADE-100 ({r30['SHADE-100']:.2f} against {r30['CSNO-100']:.2f}; with D = 10 {r10['SHADE-100']:.2f} against {r10['CSNO-100']:.2f}). "
             "Part of the advantage of CSNO in Table 5 is therefore due to a population that is too small for SHADE. A practical reading is that CSNO tolerates small populations better, while with an adequate population the two methods perform alike.")
    T[11] = (f"The last column of Table 11 should be given more weight than the mean rank, because a rank also counts differences that are too small to be significant. Read in this way, the harpoon and the lure are the components that carry the method: removing either makes the results significantly worse on seven or eight functions and better on none. "
             f"They act in partly different places. Without the harpoon, the only operator that moves a snail directly towards an elite solution, results become worse on the unimodal function F3 and on the hybrid functions F12, F13 and F19, among others. Without the lure, the only operator that ignores the current position of the snail, the mean rank on the simple multimodal functions rises from {ar('CSNO', mm)} to {ar('no-lure', mm)}, which is consistent with a loss of diversity. "
             f"The net is not supported by this experiment: the variant without it has the best mean rank ({ra['no-net']:.2f}) and is significantly better as often as it is worse (2 and 2). It was kept because the design had been fixed before this result, and a version with two operators deserves a separate test on other problems. "
             "The adaptation of dose and depth is useful on seven functions and harmful on five, so its benefit depends on the problem. "
             f"The first version has a better mean rank than the full method on the hybrid and composition functions ({ar('first-version', hyb)} and {ar('first-version', comp)}) but a much worse one on the simple multimodal functions ({ar('first-version', mm)}), and it loses the pairwise count by 9 to 2.")
    T[12] = ("Table 12 shows that the population size matters far more than the other two parameters. Moving N from 20 to 100 changes the mean rank from "
             f"{Sv['avg_rank'][Sv['algs'].index('N=20')]:.2f} to {Sv['avg_rank'][Sv['algs'].index('N=100')]:.2f}, with significant differences on up to seven of the twelve functions, while a change of the elite fraction or of c by a factor of two or three is significant on two functions at most. "
             "The elite fraction and c can hence be left at their defaults. The default N = 30 is not the best setting; it was used in the main experiments to give all algorithms the same population, and N = 100 is recommended when about 10,000 × D evaluations are available.")
    T[13] = (f"According to Table 13 CSNO is the slowest of the eight implementations: it takes {times['CSNO'] / times['SHADE']:.2f} times as long as SHADE and {times['CSNO'] / min(times.values()):.1f} times as long as {min(times, key=times.get)}. A likely reason is that our code computes the three candidate vectors for every snail and then keeps one of them, which could be avoided. "
             f"The cost amounts to about {times['CSNO'] / 1e5 * 1e6:.0f} microseconds per evaluation, which is negligible when one evaluation is a simulation but noticeable for cheap analytic functions.")
    T[14] = (f"The three problems in Table 14 lead to different judgements. On the spring and the welded beam CSNO is the most consistent method: its standard deviations ({e('Spring', 'CSNO', sd):.1E} and {e('Beam', 'CSNO', sd):.1E}) are the smallest, and its worst run is practically equal to its best. "
             f"On the pressure vessel it reaches the best known cost in its best run but its mean ({e('Vessel', 'CSNO', np.mean):.1f}) is only fifth, behind DE ({e('Vessel', 'DE', np.mean):.1f}), SHADE ({e('Vessel', 'SHADE', np.mean):.1f}), GWO and PSO. The two thicknesses of the vessel are rounded to discrete steps, "
             f"which divides the problem into separate basins, one for each pair of thicknesses. The 30 final designs of CSNO indeed fall on {len(pairs)} such pairs, and only {hit('CSNO')} runs end at the best cost, against {hit('DE')} for DE and {hit('SHADE')} for SHADE. Once a run has settled on a pair, greedy selection makes it hard to leave. For problems with discrete variables several independent runs, or another method, are advisable.")
    T[15] = ("In all three designs of Table 15 the largest constraint value is zero or negative and very close to zero. The solutions are thus feasible and lie on the boundary of the feasible region, as expected for minimum-cost designs: at least one constraint is active in each case. "
             "For the vessel the thicknesses 0.8125 and 0.4375 in are exact multiples of 0.0625 in, so the discreteness requirement is met.")
    head = {3: "What the single functions show.", 4: "What the single functions show.", 5: "What the single functions show.",
            6: "Classical functions.", 7: "CEC2017 with 10 dimensions.", 8: "CEC2017 with 30 dimensions."}
    return {k: f"**{head.get(k, f'Interpretation of Table {k}.')}** " + T[k] for k in keys}
