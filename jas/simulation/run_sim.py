"""ADEMP simulation for IONE uncertainty-aware identification audits.
Protocol: jas/protocol/04_SIMULATION_PROTOCOL_LOCKED.md (locked before run).
Usage: python jas/simulation/run_sim.py --reps 1000 --out jas/results/sim
"""
import argparse, gzip, itertools, json, math, os, sys, time
from multiprocessing import Pool

import numpy as np
from scipy.stats import norm

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from ione.inference import (Item, TableSpec, Status, identification_bounds,  # noqa
                            projection_confidence_set, population_identified_set,
                            spec_from_counts)

Z = norm.ppf(0.975)
LEVELS = {"L2": dict(totals=True, sizes=True),
          "PART": None,            # K=3 only: one of two non-target strata reported
          "SUB": None,             # all non-target strata reported (target by subtraction)
          "L3": None}              # target-stratum arm counts only


def report(level, K):
    T = K - 1
    if level == "L2":
        return dict(totals=True, sizes=True)
    if level == "PART":
        return dict(totals=True, sizes=True, events_of=(0,))
    if level == "SUB":
        return dict(totals=True, sizes=True, events_of=tuple(range(T)))
    return dict(sizes=True, events_of=(T,))


def levels_for(K):
    return ["L2", "PART", "SUB", "L3"] if K == 3 else ["L2", "SUB", "L3"]


def scenario_grid():
    cells = []
    for K, alloc, N, prev, base, eff in itertools.product(
            (2, 3), ("1:1", "2:1"), (300, 3000), (0.1, 0.4), (0.05, 0.25),
            ("null", "homog", "reversal")):
        cells.append(dict(block="main", K=K, alloc=alloc, N=N, prev=prev,
                          base=base, effect=eff))
    for N, prev, base in itertools.product((300, 3000), (0.1, 0.4), (0.05, 0.25)):
        cells.append(dict(block="transport", K=2, alloc="1:1", N=N, prev=prev,
                          base=base, effect="hidden_modifier"))
        cells.append(dict(block="nonrandom", K=2, alloc="1:1", N=N, prev=prev,
                          base=base, effect="homog"))
    for i, c in enumerate(cells):
        c["cell"] = i
    return cells


def truth(c):
    K, prev, b = c["K"], c["prev"], c["base"]
    q = [(1 - prev) / (K - 1)] * (K - 1) + [prev]
    ctrl = [min(0.9, b * m) for m in ((2.0,) if K == 2 else (1.5, 2.5))] + [b]
    if c["effect"] == "null":
        rr = [1.0] * K
    elif c["effect"] == "reversal":
        rr = [0.7] * (K - 1) + [1.3]
    else:
        rr = [0.75] * K
    trt = [min(0.99, r * p) for r, p in zip(rr, ctrl)]
    q0 = list(q)
    if c["block"] == "nonrandom":          # violates randomization: control
        q0 = [(1 - 1.5 * prev)] + [1.5 * prev]   # over-represents target
    theta = trt[-1] - ctrl[-1]
    trt_trial = list(trt)
    if c["block"] == "transport":          # hidden binary W inside target stratum
        p0 = ctrl[-1]
        def mix(w):
            return w * min(0.99, 1.5 * p0) + (1 - w) * 0.6 * p0
        trt_trial[-1] = mix(0.2)           # trial: 20% W=1
        theta = mix(0.8) - p0              # target population: 80% W=1
    return dict(q=(q0, q), p=(ctrl, trt_trial), theta=theta)


def pop_items(spec, tr):
    vals = []
    for it in spec.items:
        q, p = tr["q"][it.arm], tr["p"][it.arm]
        size = sum(q[s] for s in it.strata)
        ev = sum(q[s] * p[s] for s in it.strata)
        vals.append(size if it.kind == "size" else ev if it.kind == "events" else ev / size)
    return vals


def wald(e1, n1, e0, n0):
    if min(n1, n0) == 0:
        return math.nan, math.nan
    p1, p0 = e1 / n1, e0 / n0
    se = math.sqrt(p1 * (1 - p1) / n1 + p0 * (1 - p0) / n0)
    d = p1 - p0
    return d - Z * se, d + Z * se


def wilson(e, n):
    p = e / n
    den = 1 + Z * Z / n
    ctr = (p + Z * Z / (2 * n)) / den
    h = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / den
    return ctr - h, ctr + h


def newcombe(e1, n1, e0, n0):
    if min(n1, n0) == 0:
        return math.nan, math.nan
    p1, p0 = e1 / n1, e0 / n0
    l1, u1 = wilson(e1, n1); l0, u0 = wilson(e0, n0)
    d = p1 - p0
    return (d - math.sqrt((p1 - l1) ** 2 + (u0 - p0) ** 2),
            d + math.sqrt((u1 - p1) ** 2 + (p0 - l0) ** 2))


def status_of(lo, hi, inferential):
    if not (math.isfinite(lo) and math.isfinite(hi)):
        return "ABSTAIN"
    if hi < 0:
        return "NEG"
    if lo > 0:
        return "POS"
    return "AMB"


def run_cell(args):
    c, reps = args
    tr = truth(c)
    K = c["K"]
    n1 = c["N"] // 2 if c["alloc"] == "1:1" else 2 * c["N"] // 3
    n = (c["N"] - n1, n1)
    pop = {}
    for lev in levels_for(K):
        # population identified set uses the same item structure (dummy counts)
        dummy = spec_from_counts([[10] * K] * 2, [[1] * K] * 2, report(lev, K), (K - 1,))
        r = population_identified_set(dummy, pop_items(dummy, tr))
        pop[lev] = (r.lo, r.hi)
    rng = np.random.default_rng(20261207 + c["cell"])
    rows = []
    for rep in range(reps):
        sizes = [rng.multinomial(n[a], tr["q"][a]).tolist() for a in (0, 1)]
        events = [[int(rng.binomial(sizes[a][s], tr["p"][a][s])) for s in range(K)]
                  for a in (0, 1)]
        for lev in levels_for(K):
            sp = spec_from_counts(sizes, events, report(lev, K), (K - 1,))
            out = []
            t = time.perf_counter(); r = identification_bounds(sp)
            out.append(("IONE_ID", r.lo, r.hi, r.status.value, time.perf_counter() - t))
            t = time.perf_counter(); r = projection_confidence_set(sp)
            out.append(("IONE_UA", r.lo, r.hi, r.status.value, time.perf_counter() - t))
            if lev in ("SUB", "L3"):
                t = time.perf_counter(); r = projection_confidence_set(sp, reconstruct=False)
                out.append(("PROJ_RAW", r.lo, r.hi, r.status.value, time.perf_counter() - t))
                e1, m1 = events[1][K - 1], sizes[1][K - 1]
                e0, m0 = events[0][K - 1], sizes[0][K - 1]
                lo, hi = wald(e1, m1, e0, m0)
                out.append(("WALD", lo, hi, status_of(lo, hi, True), 0.0))
                lo, hi = newcombe(e1, m1, e0, m0)
                out.append(("NEWCOMBE", lo, hi, status_of(lo, hi, True), 0.0))
            for meth, lo, hi, st, sec in out:
                rows.append((c["cell"], rep, lev, meth, lo, hi, st, sec))
    return c, tr["theta"], pop, rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=1000)
    ap.add_argument("--out", default="jas/results/sim")
    ap.add_argument("--procs", type=int, default=os.cpu_count())
    ap.add_argument("--cells", default="")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    cells = scenario_grid()
    if a.cells:
        keep = {int(x) for x in a.cells.split(",")}
        cells = [c for c in cells if c["cell"] in keep]
    meta = []
    t0 = time.time()
    with gzip.open(os.path.join(a.out, "reps.csv.gz"), "wt") as f, Pool(a.procs) as pool:
        f.write("cell,rep,level,method,lo,hi,status,seconds\n")
        for c, theta, pop, rows in pool.imap_unordered(run_cell, [(c, a.reps) for c in cells]):
            for r in rows:
                f.write("%d,%d,%s,%s,%.6g,%.6g,%s,%.3g\n" % r)
            meta.append(dict(c, theta=theta, pop_idset=pop))
            print(f"cell {c['cell']} done {time.time() - t0:.0f}s", flush=True)
    meta.sort(key=lambda m: m["cell"])
    with open(os.path.join(a.out, "cells.json"), "w") as f:
        json.dump(dict(reps=a.reps, cells=meta, seconds=time.time() - t0), f, indent=1)


if __name__ == "__main__":
    main()
