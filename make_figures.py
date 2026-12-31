"""Redraw the five figures from the saved results (no experiment is run again): python3 make_figures.py"""
import os
import analyze as A
from make_tables import load

NEW = "CSNO"
OUT = "fig"


def main(out=OUT):
    os.makedirs(out, exist_ok=True)
    D = load()
    S = [(A.suite_stats(D, s, NEW), t) for s, t in
         (("classical", "23 classical functions"), ("cec", "CEC2017, D = 10"), ("d30", "CEC2017, D = 30"))]
    six = ["C1", "C5", "C10", "C12", "C21", "C30"]
    return {
        "CSNO_rank.png": A.fig_rank(S, NEW, f"{out}/CSNO_rank.png"),
        "CSNO_conv_classical.png": A.fig_conv(D, "classical", NEW, ["F1", "F5", "F8", "F9", "F12", "F21"],
                                              f"{out}/CSNO_conv_classical.png"),
        "CSNO_conv_cec10.png": A.fig_conv(D, "cec", NEW, six, f"{out}/CSNO_conv_cec10.png"),
        "CSNO_conv_cec30.png": A.fig_conv(D, "d30", NEW, six, f"{out}/CSNO_conv_cec30.png"),
        "CSNO_box_cec10.png": A.fig_box(D, "cec", NEW, six, f"{out}/CSNO_box_cec10.png"),
    }


if __name__ == "__main__":
    main()
