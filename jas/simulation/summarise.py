"""Summarise simulation replicates into per-cell performance with MCSE.
Usage: python jas/simulation/summarise.py jas/results/sim
Writes <dir>/06_FULL_SIMULATION_RESULTS.csv and <dir>/performance_summary.csv
"""
import csv, gzip, json, math, os, sys
from collections import defaultdict

d = sys.argv[1] if len(sys.argv) > 1 else "jas/results/sim"
meta = json.load(open(os.path.join(d, "cells.json")))
R = meta["reps"]
cells = {c["cell"]: c for c in meta["cells"]}
acc = defaultdict(lambda: defaultdict(list))
with gzip.open(os.path.join(d, "reps.csv.gz"), "rt") as f:
    for r in csv.DictReader(f):
        c = cells[int(r["cell"])]
        th = c["theta"]
        idlo, idhi = c["pop_idset"][r["level"]]
        lo, hi = float(r["lo"]), float(r["hi"])
        st = r["status"]
        fin = math.isfinite(lo) and math.isfinite(hi)
        neg = st.endswith("NEGATIVE") or st == "NEG"
        pos = st.endswith("POSITIVE") or st == "POS"
        a = acc[(c["cell"], r["level"], r["method"])]
        a["abstain"].append(0 if fin else 1)
        a["cover"].append(1 if fin and lo - 1e-12 <= th <= hi + 1e-12 else 0)
        a["cover_id"].append(1 if fin and lo <= idlo + 1e-9 and hi >= idhi - 1e-9 else 0)
        a["false_sign"].append(1 if (neg and th >= -1e-12) or (pos and th <= 1e-12) else 0)
        a["correct_sign"].append(1 if (neg and th < -1e-12) or (pos and th > 1e-12) else 0)
        if fin:
            a["width"].append(hi - lo)
            a["informative"].append(1 if hi - lo < 2 - 1e-9 else 0)
        a["sec"].append(float(r["seconds"]))


def mean_se(x):
    n = len(x)
    if n == 0:
        return math.nan, math.nan
    m = sum(x) / n
    v = sum((xi - m) ** 2 for xi in x) / (n - 1) if n > 1 else 0.0
    return m, math.sqrt(v / n)


keys = ["block", "K", "alloc", "N", "prev", "base", "effect"]
rows = []
for (cell, lev, meth), a in sorted(acc.items()):
    c = cells[cell]
    row = dict(cell=cell, **{k: c[k] for k in keys}, level=lev, method=meth,
               theta=round(c["theta"], 6), id_lo=round(c["pop_idset"][lev][0], 6),
               id_hi=round(c["pop_idset"][lev][1], 6), reps=len(a["cover"]))
    for m in ("cover", "cover_id", "false_sign", "correct_sign", "abstain", "width",
              "informative", "sec"):
        mu, se = mean_se(a[m])
        row[m] = mu
        row[m + "_mcse"] = se
    rows.append(row)
with open(os.path.join(d, "06_FULL_SIMULATION_RESULTS.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    for r in rows:
        w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})

# compact summary: by block x level x method across cells
grp = defaultdict(list)
for r in rows:
    grp[(r["block"], r["level"], r["method"])].append(r)
with open(os.path.join(d, "performance_summary.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["block", "level", "method", "cells", "min_cover", "max_mcse_at_min",
                "mean_cover", "mean_cover_id", "max_false_sign", "mean_false_sign",
                "mean_correct_sign_nonnull", "mean_width", "mean_abstain", "mean_ms"])
    for (b, lev, meth), rs in sorted(grp.items()):
        mn = min(rs, key=lambda r: r["cover"])
        nn = [r["correct_sign"] for r in rs if abs(r["theta"]) > 1e-12]
        ws = [r["width"] for r in rs if math.isfinite(r["width"])]
        w.writerow([b, lev, meth, len(rs), f"{mn['cover']:.3f}", f"{mn['cover_mcse']:.3f}",
                    f"{sum(r['cover'] for r in rs)/len(rs):.3f}",
                    f"{sum(r['cover_id'] for r in rs)/len(rs):.3f}",
                    f"{max(r['false_sign'] for r in rs):.3f}",
                    f"{sum(r['false_sign'] for r in rs)/len(rs):.3f}",
                    f"{sum(nn)/len(nn):.3f}" if nn else "",
                    f"{sum(ws)/len(ws):.3f}" if ws else "",
                    f"{sum(r['abstain'] for r in rs)/len(rs):.3f}",
                    f"{1000*sum(r['sec'] for r in rs)/len(rs):.2f}"])
print(open(os.path.join(d, "performance_summary.csv")).read())
