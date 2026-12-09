"""Generate manuscript numbers (LaTeX macros), tables and vector figures from
results files only.  Usage: python jas/manuscript/build_assets.py [simdir]"""
import csv, json, math, os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
SIM = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "jas", "results", "sim")
GEN = os.path.join(ROOT, "jas", "manuscript", "generated")
os.makedirs(GEN, exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "pdf.fonttype": 42})

real = pd.read_csv(os.path.join(ROOT, "jas", "results", "real_analyses.csv"))
sim = pd.read_csv(os.path.join(SIM, "06_FULL_SIMULATION_RESULTS.csv"))
meta = json.load(open(os.path.join(SIM, "cells.json")))
macros = {}


def mac(name, val, fmt="{:.3f}"):
    name = name.replace("L1", "LOne").replace("L2", "LTwo").replace("L3", "LThree")
    assert name.isalpha(), name
    macros[name] = fmt.format(val) if not isinstance(val, str) else val


# ---- real data numbers
def get(study, target, level, method):
    r = real[(real.study == study) & (real.target == target) & (real.level == level) & (real.method == method)]
    return r.iloc[0]

for t, tag in (("IMV", "Imv"), ("O2", "Ox"), ("noO2", "No")):
    for lev in ("L2", "PART", "SUB", "L3"):
        for meth, mt in (("IONE_ID", "Id"), ("IONE_UA", "Ua"), ("IONE_UA_noRecon", "Raw")):
            r = get("RECOVERY", t, lev, meth)
            mac(f"rec{tag}{lev}{mt}Lo", r.lo); mac(f"rec{tag}{lev}{mt}Hi", r.hi)
isis = real[real.study == "ISIS-2"]
mac("isisSupported", int((isis.status == "INFERENTIALLY_SUPPORTED_NEGATIVE").sum()), "{:d}")
mac("isisTotal", len(isis), "{:d}")

# ---- simulation numbers
main = sim[sim.block == "main"]
mac("simReps", meta["reps"], "{:d}")
mac("simCells", len(meta["cells"]), "{:d}")
mac("simMainCells", int((pd.DataFrame(meta["cells"]).block == "main").sum()), "{:d}")
mac("simMinutes", meta["seconds"] / 60, "{:.0f}")
ua = main[main.method == "IONE_UA"]
mac("uaMinCover", ua.cover.min()); mac("uaMinCoverIdset", ua.cover_id.min())
mac("uaMaxFalseSign", ua.false_sign.max())
w = main[(main.method == "WALD") & (main.level == "L3")]
mac("waldMinCover", w.cover.min()); mac("waldCellsBelow", int((w.cover < 0.95 - 2 * w.cover_mcse.clip(lower=0.0069)).sum()), "{:d}")
mac("waldCellsTotal", len(w), "{:d}"); mac("waldMaxFalseSign", w.false_sign.max())
nc = main[main.method == "NEWCOMBE"]
mac("newMinCover", nc.cover.min()); mac("newMaxFalseSign", nc.false_sign.max())
idl3 = main[(main.method == "IONE_ID") & (main.level == "L3")]
mac("idLThreeMeanCover", idl3.cover.mean()); mac("idLThreeMaxFalseSign", idl3.false_sign.max())
for lev in ("L2", "PART", "SUB", "L3"):
    s = main[(main.method == "IONE_UA") & (main.level == lev)]
    if len(s):
        mac(f"uaWidth{lev}", s.width.mean())
        mac(f"uaInform{lev}", s.informative.mean())
        nn = s[s.theta.abs() > 1e-12]
        mac(f"uaPower{lev}", nn.correct_sign.mean())
for meth, tag in (("WALD", "Wald"), ("NEWCOMBE", "New"), ("PROJ_RAW", "Raw")):
    s = main[(main.method == meth) & (main.level == "L3")]
    mac(f"width{tag}LThree", s.width.mean())
    mac(f"power{tag}LThree", s[s.theta.abs() > 1e-12].correct_sign.mean())
s = main[(main.method == "PROJ_RAW") & (main.level == "SUB")]
mac("widthRawSUB", s.width.mean())
k3 = main[main.K == 3]
for lev in ("L2", "PART"):
    for meth, mt in (("IONE_ID", "Id"), ("IONE_UA", "Ua")):
        mac(f"kThree{mt}Width{lev}", k3[(k3.level == lev) & (k3.method == meth)].width.mean())
nr = sim[(sim.block == "nonrandom") & (sim.method == "IONE_UA") & (sim.level == "L2")]
mac("nonrandomUaLTwoAbstain", nr.abstain.mean())
mac("uaAbstain", main[main.method == "IONE_UA"].abstain.max())
mac("uaMsMean", 1000 * main[main.method == "IONE_UA"].sec.mean(), "{:.1f}")
for b in ("transport", "nonrandom"):
    s = sim[(sim.block == b) & (sim.method == "IONE_UA") & (sim.level == "L3")]
    mac(f"{b}UaMinCover", s.cover.min())
    s2 = sim[(sim.block == b) & (sim.method == "WALD") & (sim.level == "L3")]
    mac(f"{b}WaldMinCover", s2.cover.min())
    s3 = sim[(sim.block == b) & (sim.method == "IONE_UA") & (sim.level == "L2")]
    mac(f"{b}UaLTwoMinCover", s3.cover.min())

with open(os.path.join(GEN, "numbers.tex"), "w") as f:
    for k, v in sorted(macros.items()):
        f.write(f"\\newcommand{{\\{k}}}{{{v}}}\n")
json.dump(macros, open(os.path.join(GEN, "numbers.json"), "w"), indent=1)

# ---- Table: performance summary by level x method (main block)
order_m = ["IONE_ID", "IONE_UA", "PROJ_RAW", "WALD", "NEWCOMBE"]
rows = []
for lev in ("L2", "PART", "SUB", "L3"):
    for m in order_m:
        s = main[(main.level == lev) & (main.method == m)]
        if not len(s):
            continue
        nn = s[s.theta.abs() > 1e-12]
        rows.append((lev, m.replace("_", r"\_"), len(s), s.cover.min(), s.cover.mean(), s.cover_mcse.max(),
                     s.false_sign.max(), nn.correct_sign.mean(), s.width.mean()))
with open(os.path.join(GEN, "table_sim.tex"), "w") as f:
    f.write("\\begin{tabular}{llrrrrrrr}\n\\toprule\nLevel & Method & Cells & Min cov. & Mean cov. & Max MCSE & Max false sign & Mean correct sign & Mean width\\\\\n\\midrule\n")
    for r in rows:
        f.write("%s & %s & %d & %.3f & %.3f & %.3f & %.3f & %.3f & %.3f\\\\\n" % r)
    f.write("\\bottomrule\n\\end{tabular}\n")
pd.DataFrame(rows, columns=["level", "method", "cells", "min_cover", "mean_cover", "max_mcse", "max_false_sign",
                            "mean_correct_sign_nonnull", "mean_width"]).to_csv(os.path.join(GEN, "table_sim.csv"), index=False)

# ---- Table: RECOVERY ladder
with open(os.path.join(GEN, "table_recovery.tex"), "w") as f:
    f.write("\\begin{tabular}{llrrlrrl}\n\\toprule\n & & \\multicolumn{3}{c}{Identification only} & \\multicolumn{3}{c}{Uncertainty aware (95\\%)}\\\\\n"
            "Stratum & Level & Lower & Upper & Status & Lower & Upper & Status\\\\\n\\midrule\n")
    lab = {"IMV": "Ventilated", "O2": "Oxygen only", "noO2": "No oxygen"}
    short = {"IDENTIFICATION_ONLY_AMBIGUOUS": "ambiguous", "IDENTIFICATION_ONLY_NEGATIVE": "negative",
             "IDENTIFICATION_ONLY_POSITIVE": "positive", "AMBIGUOUS": "ambiguous",
             "INFERENTIALLY_SUPPORTED_NEGATIVE": "supported neg.", "INFERENTIALLY_SUPPORTED_POSITIVE": "supported pos."}
    for t in ("IMV", "O2", "noO2"):
        for lev in ("L1", "L2", "PART", "SUB", "L3"):
            a, b = get("RECOVERY", t, lev, "IONE_ID"), get("RECOVERY", t, lev, "IONE_UA")
            f.write("%s & %s & %.3f & %.3f & %s & %.3f & %.3f & %s\\\\\n" % (
                lab[t] if lev == "L1" else "", lev, a.lo, a.hi, short[a.status], b.lo, b.hi, short[b.status]))
        f.write("\\addlinespace\n")
    f.write("\\bottomrule\n\\end{tabular}\n")

# ---- Figure 1: RECOVERY ladder
fig, axes = plt.subplots(1, 3, figsize=(7.0, 2.6), sharey=True)
levs = ["L1", "L2", "PART", "SUB", "L3"]
for ax, (t, title) in zip(axes, (("IMV", "Ventilated"), ("O2", "Oxygen only"), ("noO2", "No oxygen"))):
    for i, lev in enumerate(levs):
        a, b = get("RECOVERY", t, lev, "IONE_ID"), get("RECOVERY", t, lev, "IONE_UA")
        ax.plot([b.lo, b.hi], [i + 0.15] * 2, color="#1f77b4", lw=2.2, solid_capstyle="butt")
        if abs(a.hi - a.lo) < 1e-9:
            ax.plot([a.lo], [i - 0.15], marker="D", color="#d62728", ms=4)
        else:
            ax.plot([a.lo, a.hi], [i - 0.15] * 2, color="#d62728", lw=2.2, solid_capstyle="butt")
    ax.axvline(0, color="k", lw=0.6)
    ax.set_title(title); ax.set_xlim(-1.05, 1.05)
    ax.set_yticks(range(len(levs))); ax.set_yticklabels(levs)
axes[0].plot([], [], color="#d62728", lw=2.2, label="identification only")
axes[0].plot([], [], color="#1f77b4", lw=2.2, label="95% projection set")
fig.supxlabel("Risk difference of 28-day death (dexamethasone $-$ usual care)", y=0.1)
fig.legend(loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.5, -0.01))
fig.tight_layout(rect=(0, 0.12, 1, 1))
fig.savefig(os.path.join(GEN, "fig_recovery_ladder.pdf"), metadata={"CreationDate": None, "ModDate": None}); fig.savefig(os.path.join(GEN, "fig_recovery_ladder.png"), dpi=300, metadata={"Software": None})
plt.close(fig)

# ---- Figure 2: coverage and width by method at L3/SUB across main cells
fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.8))
ms = ["IONE_ID", "IONE_UA", "PROJ_RAW", "WALD", "NEWCOMBE"]
lev_sel = "L3"
for j, m in enumerate(ms):
    s = main[(main.level == lev_sel) & (main.method == m)]
    axes[0].scatter([j] * len(s), s.cover, s=6, alpha=0.6)
    axes[1].scatter([j] * len(s), s.width, s=6, alpha=0.6)
axes[0].axhline(0.95, color="k", lw=0.6, ls="--")
for ax, yl in zip(axes, ("Coverage of $\\theta$ (per cell)", "Mean width (per cell)")):
    ax.set_xticks(range(len(ms))); ax.set_xticklabels([m.replace("_", "\n") for m in ms]); ax.set_ylabel(yl)
axes[0].set_title("L3 (published target counts)"); axes[1].set_title("L3 (published target counts)")
fig.tight_layout()
fig.savefig(os.path.join(GEN, "fig_sim_l3.pdf"), metadata={"CreationDate": None, "ModDate": None}); fig.savefig(os.path.join(GEN, "fig_sim_l3.png"), dpi=300, metadata={"Software": None})
plt.close(fig)

# ---- Figure 3: informativeness of IONE_UA by level and prevalence/N
fig, ax = plt.subplots(figsize=(4.6, 2.8))
for (N, prev), mk in zip([(300, 0.1), (300, 0.4), (3000, 0.1), (3000, 0.4)], ["o", "s", "^", "D"]):
    ys = []
    for lev in ("L2", "PART", "SUB", "L3"):
        s = main[(main.method == "IONE_UA") & (main.level == lev) & (main.N == N) & (main.prev == prev) & (main.K == 3)]
        ys.append(s.width.mean() if len(s) else math.nan)
    ax.plot(range(4), ys, marker=mk, label=f"N={N}, prevalence={prev}")
ax.set_xticks(range(4)); ax.set_xticklabels(["L2", "PART", "SUB", "L3"]); ax.set_ylabel("Mean width of 95% set (K=3 scenarios)")
ax.legend(frameon=False, fontsize=7); fig.tight_layout()
fig.savefig(os.path.join(GEN, "fig_sim_width.pdf"), metadata={"CreationDate": None, "ModDate": None}); fig.savefig(os.path.join(GEN, "fig_sim_width.png"), dpi=300, metadata={"Software": None})
plt.close(fig)
print(len(macros), "macros")
