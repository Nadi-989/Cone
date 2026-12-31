"""Statistics from the saved results (no experiment is run again): python3 make_tables.py
Writes results_summary.csv and pvalues.csv and prints mean ranks and win/tie/loss counts."""
import pickle
import analyze as A

NEW = "CSNO"


def load():
    D = A.load()
    D["d30"] = pickle.load(open("res_d30.pkl", "rb"))
    D["d30"]["meta"]["problems"] = D["cec"]["meta"]["problems"]      # same functions, same optimum values
    return D


def main():
    D = load()
    suites = [("classical", "classical"), ("cec2017_d10", "cec"), ("cec2017_d30", "d30")]
    S = {s: A.suite_stats(D, s, NEW) for _, s in suites}
    A.write_pvalues(D, [(name, s, S[s]) for name, s in suites], "pvalues.csv")
    A.write_summary([(name, S[s]) for name, s in suites], "results_summary.csv")
    for name, s in suites:
        print(name)
        for a, r in sorted(zip(S[s]["algs"], S[s]["avg_rank"]), key=lambda t: t[1]):
            w = "" if a == NEW else "   {} vs {}: {}/{}/{}".format(NEW, a, *A.wtl_counts(S[s], a))
            print(f"  {a:6s} mean rank {r:.2f}{w}")


if __name__ == "__main__":
    main()
