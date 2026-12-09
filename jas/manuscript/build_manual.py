"""Supplementary file S1: IONE software manual.  Every output shown is produced
by running the package on a clearly labelled SYNTHETIC example table
(examples/manual_synthetic_age4.json), which is not used in the paper."""
import json, os, subprocess, sys, copy, textwrap
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT)
import ione
from ione.inference import (spec_from_dict, audit_table, identification_bounds, projection_confidence_set,
                            reconstructed_counts, ratio_sign)

strata = ["<50", "50-64", "65-79", ">=80"]
sizes = {"control": [150, 160, 130, 60], "treatment": [148, 158, 134, 60]}
events = {"control": [6, 13, 21, 18], "treatment": [5, 10, 16, 12]}
def table(level, target=(">=80",), timing="baseline"):
    items = []
    for a in ("control", "treatment"):
        items.append(dict(kind="events", arm=a, strata=strata, count=sum(events[a]), label=f"{a} total deaths"))
        if level in ("L2", "PART", "SUB", "L3"):
            for s in strata[:-1]:
                items.append(dict(kind="size", arm=a, strata=[s], count=sizes[a][strata.index(s)], label=f"{a} n {s}"))
        ev = {"PART": strata[:1], "SUB": strata[:-1], "L3": strata}.get(level, [])
        for s in ev:
            i = strata.index(s)
            items.append(dict(kind="risk", arm=a, strata=[s], count=events[a][i], denom=sizes[a][i], label=f"{a} deaths {s}"))
    return dict(name=f"SYNTHETIC age example, {level}", strata=strata, target=list(target),
                arm_n={a: sum(sizes[a]) for a in sizes}, stratifier_timing=timing, event_label="death",
                source="SYNTHETIC example for the manual; not real data", items=items)
ex = os.path.join(ROOT, "examples", "manual_synthetic_age4.json")
json.dump(table("SUB"), open(ex, "w"), indent=1)

def short(rep):
    return {k: rep[k] for k in ("identification_only", "uncertainty_aware", "reconstructed_target_counts")}
def fmt(obj):
    return json.dumps(obj, indent=1).replace("\\u2265", ">=")
out = []
add = out.append
add(r"""\documentclass[11pt]{article}\usepackage[a4paper,margin=2.3cm]{geometry}\input{glyphtounicode}\pdfgentounicode=1\usepackage{xurl,fancyvrb,amsmath}
\usepackage[hidelinks]{hyperref}\begin{document}
\begin{center}{\Large\bfseries Supplementary file S1. IONE software manual}\\[4pt] IONE version %s --- Identifiability-Oriented Navigation of Evidence\end{center}
All outputs below were produced by \texttt{jas/manuscript/build\_manual.py} running the package. The example table is \textbf{synthetic} (constructed for this manual; it is not real trial data and is not used in the paper): a two-arm trial with four age strata and target stratum $\ge80$ years.
\section{Installation and tests}\begin{Verbatim}[fontsize=\small]
pip install -e .[test]
python -m pytest -q
\end{Verbatim}
\section{Input}
A table is a JSON object (schema \texttt{docs/table\_spec.schema.json}): \texttt{strata}, \texttt{arm\_n} (control, treatment), \texttt{target} (one or more strata), \texttt{stratifier\_timing} (\texttt{baseline} or \texttt{post\_randomization}), \texttt{event\_label}, \texttt{source}, and \texttt{items}. Each item has \texttt{kind} = \texttt{size} (number of patients in the listed strata), \texttt{events} (number of events in the listed strata, denominator = arm size) or \texttt{risk} (events in the listed strata with denominator \texttt{denom} = the stratum-set size), plus \texttt{arm}, \texttt{strata}, \texttt{count} and an optional \texttt{label}. Only published numbers should be entered.
""" % ione.__version__)
add(r"\section{Example data (synthetic)}Full counts from which the reported items are taken:\begin{Verbatim}[fontsize=\small]" + "\n" +
    "\n".join(f"{a:9s} n={sizes[a]}  deaths={events[a]}" for a in sizes) + "\n" + r"\end{Verbatim}")
add(r"\section{Information levels: identification-only and uncertainty-aware output}"
    r"For each reporting level the function \texttt{audit\_table} returns both outputs. Identification-only sets use the published numbers as if exact; the 95\% projection set accounts for sampling.\begin{Verbatim}[fontsize=\scriptsize]")
for lev in ("L1", "L2", "PART", "SUB", "L3"):
    rep = audit_table(spec_from_dict(table(lev)))
    i, u = rep["identification_only"], rep["uncertainty_aware"]
    add(f"{lev:5s} ID [{i['lo']:+.3f}, {i['hi']:+.3f}] {i['status']:32s} UA [{u['lo']:+.3f}, {u['hi']:+.3f}] {u['status']}")
add(r"\end{Verbatim}")
add(r"\section{Full traceable report (SUB level)}At SUB the target counts follow by subtraction; IONE reports them and uses the two-item interval.\begin{Verbatim}[fontsize=\scriptsize]")
rep = audit_table(spec_from_dict(table("SUB")))
rep["items"] = rep["items"][:3] + [{"...": f"{len(rep['items']) - 3} further items"}]
add(fmt(rep))
add(r"\end{Verbatim}")
add(r"\section{Target unions and thresholds}The target may be a union of strata, and \texttt{delta} sets a clinically motivated threshold (status refers to $\theta<\delta$ or $\theta>\delta$).\begin{Verbatim}[fontsize=\scriptsize]")
sp = spec_from_dict(table("L3", target=("65-79", ">=80")))
add(textwrap.fill("target 65-79 + >=80, L3: " + fmt(short(audit_table(sp))["uncertainty_aware"]).replace("\n", " "), 96, subsequent_indent="    "))
for d in (0.0, -0.05):
    cs = projection_confidence_set(spec_from_dict(table("L3")), 0.05, d)
    add(f"target >=80, L3, delta={d:+.2f}: {cs.status.value} [{cs.lo:+.3f}, {cs.hi:+.3f}]")
add(r"\end{Verbatim}")
add(r"\section{Lower-level functions}\begin{Verbatim}[fontsize=\scriptsize]")
sp = spec_from_dict(table("PART"))
b = identification_bounds(sp); c = projection_confidence_set(sp, 0.05)
add(f"identification_bounds(spec): {b.status.value} [{b.lo:+.4f}, {b.hi:+.4f}]")
add(f"projection_confidence_set(spec, 0.05): {c.status.value} [{c.lo:+.4f}, {c.hi:+.4f}] level={c.level}")
c2 = projection_confidence_set(sp, 0.05, randomized=False)
add(f"projection_confidence_set(spec, 0.05, randomized=False): [{c2.lo:+.4f}, {c2.hi:+.4f}]")
add(f"reconstructed_counts(SUB spec): {reconstructed_counts(spec_from_dict(table('SUB')))}")
r = ratio_sign(30.0, 10.0)
add(textwrap.fill("ratio_sign(30% odds reduction, SD 10): " + str({k: (v.value if hasattr(v, "value") else v) for k, v in r.items()}), 96, subsequent_indent="    "))
add(r"\end{Verbatim}")
add(r"\section{Refusals}\begin{Verbatim}[fontsize=\scriptsize]")
add("post-randomization stratifier: " + audit_table(spec_from_dict(table("L3", timing="post_randomization")))["uncertainty_aware"]["status"])
bad = table("L3"); bad["items"][0]["count"] = 1
add("contradictory items (total deaths < stratum deaths): " + audit_table(spec_from_dict(bad))["uncertainty_aware"]["status"])
add("solver status other than optimal -> SOLVER_FAILURE (no sign statement); see test_solver_failure_abstains")
add(r"\end{Verbatim}")
cli = subprocess.run([sys.executable, "-m", "ione.cli", "infer", "--json", ex], capture_output=True, text=True, cwd=ROOT).stdout
add(r"\section{Command line}\begin{Verbatim}[fontsize=\scriptsize]" + "\n$ ione infer --json examples/manual_synthetic_age4.json\n" +
    "\n".join(cli.splitlines()[:28]) + "\n...\n" + r"\end{Verbatim}")
add(r"""Legacy commands kept for compatibility: \texttt{ione audit --study recovery}, \texttt{ione audit --csv file.csv}, \texttt{ione borrow-check --study recovery --target noO2}.
\section{Reproducing the paper}\begin{Verbatim}[fontsize=\small]
bash jas/reproduce.sh        # tests, real-data audits, simulation, figures, manuscript
REPS=50 bash jas/reproduce.sh   # quick check with 50 replicates per scenario
\end{Verbatim}
\section{Interpretation rules}
IDENTIFICATION\_ONLY statuses are not inferential. A sign statement does not imply a treatment recommendation. Ratio summaries give signs only. The output refers to the trial population; transport, unmeasured effect modification and utilities are not addressed.
\end{document}""")
D = os.path.dirname(os.path.abspath(__file__))
open(os.path.join(D, "S1_software_manual.tex"), "w").write("\n".join(out))
print("ok")
