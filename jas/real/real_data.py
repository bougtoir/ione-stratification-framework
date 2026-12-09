"""Extract source-verified aggregate counts from the archived raw files in
data/raw and run the IONE audits reported in the manuscript.
Outputs: jas/results/07_REAL_AGGREGATE_DATA_LEDGER.csv, jas/results/real_analyses.csv
"""
import csv, json, math, os, re, sys

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, ROOT)
from ione.inference import (Item, TableSpec, identification_bounds,  # noqa
                            projection_confidence_set, ratio_sign, spec_from_counts)

RAW = os.path.join(ROOT, "data", "raw")
OUT = os.path.join(ROOT, "jas", "results")


def text(fn):
    s = open(os.path.join(RAW, fn), encoding="utf-8").read()
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s))


def candidates(pct, n):
    """Integers e with round(100 e / n, 1) == pct."""
    return [e for e in range(n + 1) if abs(round(100 * e / n, 1) - pct) < 1e-9]


def recover_with_total(pcts, ns, total):
    """Unique combination of per-stratum counts matching 1-dp percentages
    and the published arm total; error if none or several."""
    import itertools
    combos = [c for c in itertools.product(*[candidates(p, n) for p, n in zip(pcts, ns)])
              if sum(c) == total]
    if len(combos) != 1:
        raise ValueError(f"recovery not unique: {combos}")
    return combos[0]


def recovery():
    t = text("recovery_PMC7383595_fulltext.xml")
    m = re.search(r"Respiratory support received — no\. \(%\) No oxygen (\d+) \(\d+\) (\d+) .*?"
                  r"Oxygen only (\d+) \(\d+\) (\d+) .*?Invasive mechanical ventilation (\d+) \(\d+\) (\d+)", t)
    no_t, no_c, o2_t, o2_c, imv_t, imv_c = map(int, m.groups())
    tot = re.search(r"(\d+) patients \(([\d.]+)%\) in the dexamethasone group and (\d+) patients "
                    r"\(([\d.]+)%\) in the usual care group died within 28", t)
    e_t, e_c = int(tot.group(1)), int(tot.group(3))
    n_t, n_c = no_t + o2_t + imv_t, no_c + o2_c + imv_c
    pcts = {}
    for key, pat in (("IMV", r"invasive mechanical ventilation \(([\d.]+)% vs\. ([\d.]+)%"),
                     ("O2", r"oxygen without invasive mechanical ventilation \(([\d.]+)% vs\. ([\d.]+)%"),
                     ("noO2", r"no respiratory support at randomization \(([\d.]+)% vs\. ([\d.]+)%")):
        pcts[key] = tuple(map(float, re.search(pat, t).groups()))
    sizes = {"IMV": (imv_c, imv_t), "O2": (o2_c, o2_t), "noO2": (no_c, no_t)}
    keys = list(sizes)
    ec_ = recover_with_total([pcts[k][1] for k in keys], [sizes[k][0] for k in keys], e_c)
    et_ = recover_with_total([pcts[k][0] for k in keys], [sizes[k][1] for k in keys], e_t)
    events = {k: (ec_[i], et_[i]) for i, k in enumerate(keys)}
    assert (n_t, n_c) == (2104, 4321)
    return dict(sizes=sizes, events=events, totals=((e_c, n_c), (e_t, n_t)), pcts=pcts)


def isis2():
    s = open(os.path.join(RAW, "isis2_pubmed_2899772.xml"), encoding="utf-8").read()
    a = " ".join(re.findall(r"<AbstractText[^>]*>(.*?)</AbstractText>", s, re.S))
    a = re.sub(r"\s+", " ", a)
    sk = re.search(r"(\d+)/(\d+) \([\d.]+%\) among patients allocated streptokinase infusion vs "
                   r"(\d+)/(\d+)", a).groups()
    asa = re.search(r"(\d+)/(\d+) \([\d.]+%\) vascular deaths among patients allocated aspirin tablets vs "
                    r"(\d+)/(\d+)", a).groups()
    both = re.search(r"(\d+)/(\d+) \([\d.]+%\) among patients allocated both active agents vs "
                     r"(\d+)/(\d+)", a).groups()
    tm = re.search(r"odds reductions at 0-4, 5-12, and 13-24 hours: (.*?)\)", a).group(1)
    nums = [tuple(map(int, x)) for x in re.findall(r"(\d+)% SD (\d+)", tm)]
    assert len(nums) == 9
    strata = ("0-4 h", "5-12 h", "13-24 h")
    comps = ("streptokinase", "aspirin", "streptokinase+aspirin")
    sub = [dict(comparison=c, stratum=st, reduction=nums[3 * i + j][0], sd=nums[3 * i + j][1])
           for i, c in enumerate(comps) for j, st in enumerate(strata)]
    return dict(sk=tuple(map(int, sk)), asa=tuple(map(int, asa)), both=tuple(map(int, both)),
                time_strata=sub)


def react():
    d = json.load(open(os.path.join(RAW, "react_europepmc_search_32876694.json")))
    a = d["resultList"]["result"][0]["abstractText"]
    m = re.search(r"There were (\d+) deaths among the (\d+) patients randomized to corticosteroids "
                  r"and (\d+) deaths among the (\d+) patients", a)
    return tuple(map(int, m.groups()))


def main():
    os.makedirs(OUT, exist_ok=True)
    R, I, X = recovery(), isis2(), react()
    led = []
    src_r = "data/raw/recovery_PMC7383595_fulltext.xml"
    for k, (nc, nt) in R["sizes"].items():
        led.append(["RECOVERY", "28-day death", k, "usual care", R["events"][k][0], nc, src_r,
                    "Table 1 (stratum size); Results text (% died)",
                    "unique integer combination matching 1-dp percentages and published arm total; equals Figure 3 counts in prior ledger ajs/audit/r_ledger.csv"])
        led.append(["RECOVERY", "28-day death", k, "dexamethasone", R["events"][k][1], nt, src_r,
                    "Table 1 (stratum size); Results text (% died)",
                    "unique integer combination matching 1-dp percentages and published arm total; equals Figure 3 counts in prior ledger ajs/audit/r_ledger.csv"])
    (ec, nc), (et, nt) = R["totals"]
    led += [["RECOVERY", "28-day death", "all", "usual care", ec, nc, src_r, "Results text", "direct"],
            ["RECOVERY", "28-day death", "all", "dexamethasone", et, nt, src_r, "Results text", "direct"]]
    src_i = "data/raw/isis2_pubmed_2899772.xml"
    for lab, v in (("streptokinase vs placebo infusion", I["sk"]), ("aspirin vs placebo tablets", I["asa"]),
                   ("both vs neither", I["both"])):
        led.append(["ISIS-2", "5-week vascular death", "all", lab, f"{v[0]}/{v[1]} vs {v[2]}/{v[3]}", "",
                    src_i, "Abstract", "direct"])
    for s in I["time_strata"]:
        led.append(["ISIS-2", "5-week vascular death", s["stratum"], s["comparison"],
                    f"odds reduction {s['reduction']}% SD {s['sd']}", "", src_i, "Abstract",
                    "published ratio summary; arm-by-stratum counts not in archived source"])
    led.append(["WHO REACT", "28-day all-cause death", "all", "corticosteroids vs usual care/placebo",
                f"{X[0]}/{X[1]} vs {X[2]}/{X[3]}", "", "data/raw/react_europepmc_search_32876694.json",
                "Abstract", "direct (prospective meta-analysis of 7 trials)"])
    with open(os.path.join(OUT, "07_REAL_AGGREGATE_DATA_LEDGER.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["study", "outcome", "stratum", "arm_or_comparison", "events_or_summary", "n",
                    "source_file", "location", "extraction_verification"])
        w.writerows(led)

    rows = []
    order = ["IMV", "O2", "noO2"]
    sizes = [[R["sizes"][k][0] for k in order], [R["sizes"][k][1] for k in order]]
    events = [[R["events"][k][0] for k in order], [R["events"][k][1] for k in order]]
    for ti, tname in enumerate(order):
        others = tuple(i for i in range(3) if i != ti)
        reps = {"L1": dict(totals=True), "L2": dict(totals=True, sizes=True),
                "PART": dict(totals=True, sizes=True, events_of=others[:1]),
                "SUB": dict(totals=True, sizes=True, events_of=others),
                "L3": dict(sizes=True, events_of=(ti,))}
        for lev, rep in reps.items():
            sp = spec_from_counts(sizes, events, rep, (ti,))
            for meth, r in (("IONE_ID", identification_bounds(sp)),
                            ("IONE_UA", projection_confidence_set(sp)),
                            ("IONE_UA_noRecon", projection_confidence_set(sp, reconstruct=False))):
                rows.append(["RECOVERY", tname, lev, meth, r.lo, r.hi, r.status.value, len(sp.items),
                             "deliberate ablation (L3 published)" if lev != "L3" else "published L3"])
    for s in I["time_strata"]:
        o = ratio_sign(s["reduction"], s["sd"])
        rows.append(["ISIS-2", f"{s['comparison']} {s['stratum']}", "RATIO", "ratio_sign",
                     o["reduction_ci"][0], o["reduction_ci"][1], o["status"].value, 1,
                     "percent odds reduction CI (normal approx); RD magnitude UNSUPPORTED"])
    sp = spec_from_counts([[1, 1], [1, 1]], [[0, 0], [0, 0]], dict(sizes=True, events_of=(0, 1)), (0,),
                          stratifier_timing="post_randomization")
    r = identification_bounds(sp)
    rows.append(["WHO REACT", "serious adverse event subgroup", "-", "IONE_ID", r.lo, r.hi,
                 r.status.value, 0, r.detail])
    with open(os.path.join(OUT, "real_analyses.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["study", "target", "level", "method", "lo", "hi", "status", "n_items", "note"])
        for row in rows:
            w.writerow([f"{x:.6f}" if isinstance(x, float) else x for x in row])


if __name__ == "__main__":
    main()
