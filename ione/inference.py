"""Uncertainty-aware identification audit for published aggregate tables.

Model.  In a two-arm randomized trial, each arm ``a`` in {0 (control),
1 (treatment)} has a population distribution over ``K`` mutually exclusive
baseline strata and a binary outcome.  The unknowns are the cell
probabilities ``r[a, s, y] = P(X=s, Y=y | A=a)``.  A published table reports
*items*, each a count with a known binomial denominator:

``size``    n_aS  ~ Bin(n_a,  P(X in S | A=a))
``events``  e_aS  ~ Bin(n_a,  P(X in S, Y=1 | A=a))
``risk``    e_aS | n_aS ~ Bin(n_aS, P(Y=1 | X in S, A=a))

Every item is linear (``risk`` after multiplying through by the size) in
``r``, so both the identified set and its projection confidence set for
the target-stratum risk difference

    theta = P(Y=1 | X in T, A=1) - P(Y=1 | X in T, A=0)

are linear-fractional programs, solved exactly through the Charnes-Cooper
transformation with HiGHS.

Two outputs, never conflated:

* ``identification_bounds`` -- plug-in (sample) identified set: reported
  sample proportions are imposed as equalities; arm compositions are taken
  as observed.  Labelled IDENTIFICATION_ONLY_*; it carries no sampling
  uncertainty and must not be read as inference.
* ``projection_confidence_set`` -- each item is replaced by an exact
  Clopper-Pearson interval at level ``alpha / m`` (Bonferroni over the
  ``m`` reported items).  With probability at least ``1 - alpha`` every
  item interval covers its population value, in which case the projected
  set contains the whole population identified set and hence ``theta``.
  The guarantee is finite-sample and conservative.  Under randomization the
  population stratum distribution is common to the two arms
  (``randomized=True``); the restriction is dropped otherwise.
"""
from __future__ import annotations

import math
from dataclasses import replace, dataclass, field
from enum import Enum
from typing import Sequence

import numpy as np
from scipy.optimize import linprog
from scipy.stats import beta, norm


class Status(str, Enum):
    IDENTIFICATION_ONLY_NEGATIVE = "IDENTIFICATION_ONLY_NEGATIVE"
    IDENTIFICATION_ONLY_POSITIVE = "IDENTIFICATION_ONLY_POSITIVE"
    IDENTIFICATION_ONLY_AMBIGUOUS = "IDENTIFICATION_ONLY_AMBIGUOUS"
    INFERENTIALLY_SUPPORTED_NEGATIVE = "INFERENTIALLY_SUPPORTED_NEGATIVE"
    INFERENTIALLY_SUPPORTED_POSITIVE = "INFERENTIALLY_SUPPORTED_POSITIVE"
    AMBIGUOUS = "AMBIGUOUS"
    INFEASIBLE = "INFEASIBLE"
    UNSUPPORTED = "UNSUPPORTED"
    SOLVER_FAILURE = "SOLVER_FAILURE"


KINDS = ("size", "events", "risk")


@dataclass(frozen=True)
class Item:
    """One published count.  ``strata`` is the set S of stratum indices."""
    kind: str
    arm: int
    strata: tuple
    count: int
    denom: int
    label: str = ""

    def __post_init__(self):
        if self.kind not in KINDS:
            raise ValueError(f"unknown item kind {self.kind!r}")
        if self.arm not in (0, 1):
            raise ValueError("arm must be 0 (control) or 1 (treatment)")
        if not (0 <= self.count <= self.denom) or self.denom <= 0:
            raise ValueError(f"invalid count {self.count}/{self.denom} ({self.label})")


@dataclass
class TableSpec:
    n_strata: int
    arm_n: tuple                 # (n_control, n_treatment)
    items: Sequence[Item]
    target: tuple                # target stratum set T
    stratifier_timing: str = "baseline"
    event_label: str = "event"
    name: str = ""
    notes: dict = field(default_factory=dict)

    def check(self):
        """Return a reason string if the specification is unsupported."""
        if self.stratifier_timing != "baseline":
            return ("stratifier is not a baseline (pre-randomization) "
                    "characteristic; conditioning on it does not define a "
                    "randomized comparison")
        if not self.target:
            return "no target stratum"
        for s in tuple(self.target) + tuple(
                s for it in self.items for s in it.strata):
            if not (0 <= s < self.n_strata):
                raise ValueError(f"stratum index {s} out of range")
        for it in self.items:
            if it.kind in ("size", "events") and it.denom != self.arm_n[it.arm]:
                raise ValueError(f"{it.label}: denominator {it.denom} is not the arm size")
        return None


@dataclass
class SetResult:
    status: Status
    lo: float
    hi: float
    level: float | None          # nominal coverage, None for identification-only
    detail: str = ""
    arm_bounds: tuple = ()       # ((lo0, hi0), (lo1, hi1)) risk bounds per arm


def clopper_pearson(x, n, alpha):
    lo = 0.0 if x == 0 else float(beta.ppf(alpha / 2, x, n - x + 1))
    hi = 1.0 if x == n else float(beta.ppf(1 - alpha / 2, x + 1, n - x))
    return lo, hi


# ---------------------------------------------------------------------------
# constraint construction (variables r[a, s, y]; index a*2K + 2s + y)

def _idx(K, a, s, y):
    return a * 2 * K + 2 * s + y


def _functional(K, it):
    """Row vectors (numerator, size) of an item over the 4K cells."""
    num = np.zeros(4 * K)
    size = np.zeros(4 * K)
    for s in it.strata:
        size[_idx(K, it.arm, s, 0)] = size[_idx(K, it.arm, s, 1)] = 1.0
        num[_idx(K, it.arm, s, 1)] = 1.0
    if it.kind == "size":
        return size, None
    if it.kind == "events":
        return num, None
    return num, size          # risk: num / size


def _item_rows(K, it, lo, hi):
    """Linear inequality rows  A r <= b  encoding lo <= functional <= hi."""
    f, size = _functional(K, it)
    if size is None:
        return [f, -f], [hi, -lo]
    return [f - hi * size, lo * size - f], [0.0, 0.0]


def _cc_solve(K, A_ub, b_ub, A_eq, b_eq, arms_obj, target):
    """Charnes-Cooper: optimise sum_{s in T} r[1,s,1]-r[0,s,1] (or one arm)
    divided by the common target size.  Returns (min, max, status)."""
    n = 4 * K
    # variables z = (y_0..y_{n-1}, t);  y = t r
    def hom(A, b):
        A = np.asarray(A, float).reshape(-1, n)
        return np.hstack([A, -np.asarray(b, float).reshape(-1, 1)])
    Aub = hom(A_ub, b_ub) if len(A_ub) else None
    Aeq = hom(A_eq, b_eq) if len(A_eq) else np.zeros((0, n + 1))
    den_arm = arms_obj[-1]
    norm_row = np.zeros(n + 1)
    for s in target:
        norm_row[_idx(K, den_arm, s, 0)] = norm_row[_idx(K, den_arm, s, 1)] = 1.0
    Aeq = np.vstack([Aeq, norm_row])
    beq = np.zeros(Aeq.shape[0]); beq[-1] = 1.0
    c = np.zeros(n + 1)
    for a, sign in zip(arms_obj, (1.0, -1.0) if len(arms_obj) == 2 else (1.0,)):
        for s in target:
            c[_idx(K, a, s, 1)] = sign
    bub = np.zeros(Aub.shape[0]) if Aub is not None else None
    out = []
    for sgn in (1.0, -1.0):
        res = linprog(sgn * c, A_ub=Aub, b_ub=bub, A_eq=Aeq, b_eq=beq,
                      bounds=[(0, None)] * (n + 1), method="highs")
        if res.status == 2:
            return math.nan, math.nan, "infeasible"
        if res.status != 0:
            return math.nan, math.nan, f"solver status {res.status}"
        out.append(sgn * res.fun)
    return out[0], out[1], "ok"


def _base_eq(K, arms):
    A, b = [], []
    for a in arms:
        row = np.zeros(4 * K); row[a * 2 * K:(a + 1) * 2 * K] = 1.0
        A.append(row); b.append(1.0)
    return A, b


def _arm_risk_bounds(spec, intervals, arm):
    K = spec.n_strata
    A_ub, b_ub = [], []
    for it, (lo, hi) in zip(spec.items, intervals):
        if it.arm == arm:
            rows, rhs = _item_rows(K, it, lo, hi)
            A_ub += rows; b_ub += rhs
    A_eq, b_eq = _base_eq(K, (arm,))
    # cells of the other arm are pinned to zero (they are absent from the LP)
    other = 1 - arm
    for s in range(K):
        for y in (0, 1):
            row = np.zeros(4 * K); row[_idx(K, other, s, y)] = 1.0
            A_eq.append(row); b_eq.append(0.0)
    return _cc_solve(K, A_ub, b_ub, A_eq, b_eq, (arm,), spec.target)


def _verdict(lo, hi, delta, inferential, tol=1e-12):
    if inferential:
        if hi < delta - tol:
            return Status.INFERENTIALLY_SUPPORTED_NEGATIVE
        if lo > delta + tol:
            return Status.INFERENTIALLY_SUPPORTED_POSITIVE
        return Status.AMBIGUOUS
    if hi < delta - tol:
        return Status.IDENTIFICATION_ONLY_NEGATIVE
    if lo > delta + tol:
        return Status.IDENTIFICATION_ONLY_POSITIVE
    return Status.IDENTIFICATION_ONLY_AMBIGUOUS


def _separable(spec, intervals, delta, level, label):
    b0 = _arm_risk_bounds(spec, intervals, 0)
    b1 = _arm_risk_bounds(spec, intervals, 1)
    for b in (b0, b1):
        if b[2] == "infeasible":
            return SetResult(Status.INFEASIBLE, math.nan, math.nan, level,
                             f"{label}: reported items are mutually inconsistent")
        if b[2] != "ok":
            return SetResult(Status.SOLVER_FAILURE, math.nan, math.nan, level,
                             f"{label}: {b[2]}; abstaining")
    lo, hi = b1[0] - b0[1], b1[1] - b0[0]
    return SetResult(_verdict(lo, hi, delta, level is not None), lo, hi, level,
                     label, ((b0[0], b0[1]), (b1[0], b1[1])))


def _determined_sizes(spec, a):
    """Stratum sizes of arm ``a`` fixed exactly by single-stratum size items."""
    known = {it.strata[0]: it.count for it in spec.items if it.arm == a
             and it.kind == "size" and len(it.strata) == 1}
    missing = set(range(spec.n_strata)) - set(known)
    if len(missing) == 1:
        known[missing.pop()] = spec.arm_n[a] - sum(known.values())
    return known


def _with_implied_sizes(spec):
    """A ``risk`` item's denominator is a published stratum size; add it as a
    ``size`` item unless the reported sizes already fix it."""
    extra = []
    for a in (0, 1):
        known = _determined_sizes(spec, a)
        seen = {(tuple(sorted(it.strata)), it.count) for it in spec.items
                if it.arm == a and it.kind == "size"}
        for it in spec.items:
            S = tuple(sorted(it.strata))
            if (it.arm != a or it.kind != "risk" or (S, it.denom) in seen
                    or (all(t in known for t in S)
                        and sum(known[t] for t in S) == it.denom)):
                continue
            seen.add((S, it.denom))
            extra.append(Item("size", a, S, it.denom, spec.arm_n[a],
                              f"{it.label} (implied size)"))
    if not extra:
        return spec
    return replace(spec, items=list(spec.items) + extra)


def _counts_consistent(spec):
    """False if no pair of arm-specific distributions reproduces every
    observed proportion exactly (a reporting error), else True."""
    if any(it.kind == "risk" and it.denom > spec.arm_n[it.arm]
           for it in spec.items):
        return False
    spec = _with_implied_sizes(spec)
    K = spec.n_strata
    A_eq, b_eq = _base_eq(K, (0, 1))
    for it in spec.items:
        f, size = _functional(K, it)
        p = it.count / it.denom
        A_eq.append(f if size is None else f - p * size)
        b_eq.append(p if size is None else 0.0)
    res = linprog(np.zeros(4 * K), A_eq=np.array(A_eq), b_eq=np.array(b_eq),
                  bounds=(0, None), method="highs")
    return res.status != 2


def identification_bounds(spec: TableSpec, delta: float = 0.0) -> SetResult:
    """Identified set of the stratum risk difference when the population
    margins equal the observed sample proportions (continuous relaxation;
    not restricted to integer-realizable tables)."""
    why = spec.check()
    if why:
        return SetResult(Status.UNSUPPORTED, math.nan, math.nan, None, why)
    if not _counts_consistent(spec):
        return SetResult(Status.INFEASIBLE, math.nan, math.nan, None,
                         "observed counts are mutually inconsistent")
    spec = _with_implied_sizes(spec)
    point = [(it.count / it.denom,) * 2 for it in spec.items]
    return _separable(spec, point, delta, None,
                      "identification only (plug-in sample proportions)")


def projection_confidence_set(spec: TableSpec, alpha: float = 0.05,
                              delta: float = 0.0,
                              randomized: bool = True,
                              reconstruct: bool = True) -> SetResult:
    """Bonferroni-Clopper-Pearson projection confidence set for theta."""
    why = spec.check()
    if why:
        return SetResult(Status.UNSUPPORTED, math.nan, math.nan, 1 - alpha, why)
    if not _counts_consistent(spec):
        return SetResult(Status.INFEASIBLE, math.nan, math.nan, 1 - alpha,
                         "observed counts are mutually inconsistent "
                         "(reporting error); no inference")
    spec = _with_implied_sizes(spec)
    m = len(spec.items)
    if m == 0:
        return SetResult(_verdict(-1.0, 1.0, delta, True), -1.0, 1.0,
                         1 - alpha, "no reported items: trivial set")
    if reconstruct:
        rec = reconstructed_counts(spec)
        if rec is not None:
            (e0, n0), (e1, n1) = rec
            l0, h0 = clopper_pearson(e0, n0, alpha / 2)
            l1, h1 = clopper_pearson(e1, n1, alpha / 2)
            lo, hi = l1 - h0, h1 - l0
            return SetResult(_verdict(lo, hi, delta, True), lo, hi, 1 - alpha,
                             "target counts reconstructed exactly from the "
                             "report; Bonferroni-Clopper-Pearson over 2 arms",
                             ((l0, h0), (l1, h1)))
    ints = [clopper_pearson(it.count, it.denom, alpha / m) for it in spec.items]
    if not randomized:
        return _separable(spec, ints, delta, 1 - alpha,
                          f"projection, Bonferroni over {m} items, arm-specific strata")
    return _project(spec, ints, delta, 1 - alpha,
                    f"projection, Bonferroni over {m} items, randomized strata")


def _project(spec, ints, delta, level, label):
    K = spec.n_strata
    A_ub, b_ub = [], []
    for it, (lo, hi) in zip(spec.items, ints):
        rows, rhs = _item_rows(K, it, lo, hi)
        A_ub += rows; b_ub += rhs
    A_eq, b_eq = _base_eq(K, (0, 1))
    for s in range(K):          # randomization: common stratum distribution
        row = np.zeros(4 * K)
        row[_idx(K, 1, s, 0)] = row[_idx(K, 1, s, 1)] = 1.0
        row[_idx(K, 0, s, 0)] = row[_idx(K, 0, s, 1)] = -1.0
        A_eq.append(row); b_eq.append(0.0)
    lo, hi, st = _cc_solve(K, A_ub, b_ub, A_eq, b_eq, (1, 0), spec.target)
    if st == "infeasible":
        return SetResult(Status.INFEASIBLE, math.nan, math.nan, level,
                         "no population distribution is compatible with all "
                         "item intervals under randomization")
    if st != "ok":
        return SetResult(Status.SOLVER_FAILURE, math.nan, math.nan, level,
                         st + "; abstaining")
    return SetResult(_verdict(lo, hi, delta, level is not None), lo, hi, level, label)


def population_identified_set(spec: TableSpec, values) -> SetResult:
    """Population identified set when each item's population value is known
    exactly (``values`` aligned with ``spec.items``); randomized strata."""
    return _project(spec, [(v, v) for v in values], 0.0, None,
                    "population identified set (known margins)")


def target_sizes(spec):
    """Per-arm target-stratum counts implied exactly by the report, or None."""
    T = set(spec.target)
    out = []
    for a in (0, 1):
        n = None
        for it in spec.items:
            if it.arm == a and it.kind == "risk" and set(it.strata) == T:
                n = it.denom
        if n is None:
            known = {s: it.count for it in spec.items if it.arm == a
                     and it.kind == "size" and len(it.strata) == 1
                     for s in it.strata}
            rest = set(range(spec.n_strata)) - T
            if T <= set(known):
                n = sum(known[s] for s in T)
            elif rest <= set(known):
                n = spec.arm_n[a] - sum(known[s] for s in rest)
        out.append(n)
    return out


def reconstructed_counts(spec, tol=1e-7):
    """((e0, n0), (e1, n1)) if the target-stratum counts are algebraically
    determined by the report (e.g. L3, or totals minus other strata)."""
    sizes = target_sizes(spec)
    if any(n is None or n <= 0 for n in sizes):
        return None
    idb = identification_bounds(spec)
    if idb.status in (Status.UNSUPPORTED, Status.INFEASIBLE, Status.SOLVER_FAILURE):
        return None
    out = []
    for a, n in enumerate(sizes):
        lo, hi = idb.arm_bounds[a]
        e = lo * n
        if hi - lo > tol or abs(e - round(e)) > 1e-6:
            return None
        out.append((int(round(e)), n))
    return tuple(out)


# ---------------------------------------------------------------------------
# reported ratio estimates (OR / RR) for a stratum

def ratio_sign(reduction_pct: float, sd_pct: float, alpha: float = 0.05):
    """Sign statement from a published percentage odds (or risk) reduction
    with its SD, using a normal approximation on the published scale.

    The sign of a risk difference, risk ratio and odds ratio computed in the
    same stratum population coincide, so a sign statement transfers across
    scales; the *magnitude* on the risk-difference scale does not, and is
    returned as UNSUPPORTED unless stratum baseline risks are supplied."""
    z = norm.ppf(1 - alpha / 2)
    lo, hi = reduction_pct - z * sd_pct, reduction_pct + z * sd_pct
    if lo > 0:
        st = Status.INFERENTIALLY_SUPPORTED_NEGATIVE   # lower event odds
    elif hi < 0:
        st = Status.INFERENTIALLY_SUPPORTED_POSITIVE
    else:
        st = Status.AMBIGUOUS
    return dict(status=st, reduction_ci=(lo, hi), level=1 - alpha,
                rd_magnitude=Status.UNSUPPORTED.value,
                note="sign only; RD magnitude needs stratum baseline risk")


# ---------------------------------------------------------------------------
# convenience builders

def spec_from_counts(sizes, events, report, target, name="",
                     stratifier_timing="baseline"):
    """Build a TableSpec from full arm-by-stratum counts and a reporting
    pattern (used by simulations and examples).

    sizes[a][s], events[a][s]: counts.  ``report`` keys:
      'sizes'       -> per-arm stratum sizes for all strata
      'totals'      -> per-arm total events
      'events_of'   -> iterable of strata whose per-arm event counts are
                       reported (as ``risk`` items conditional on size)
    """
    K = len(sizes[0])
    n = (int(sum(sizes[0])), int(sum(sizes[1])))
    items = []
    for a in (0, 1):
        if report.get("totals"):
            items.append(Item("events", a, tuple(range(K)), int(sum(events[a])),
                              n[a], f"arm{a} total events"))
        if report.get("sizes"):
            for s in range(K - 1):      # the last size follows from the total
                items.append(Item("size", a, (s,), int(sizes[a][s]), n[a],
                                  f"arm{a} stratum{s} size"))
        for s in report.get("events_of", ()):
            if sizes[a][s] > 0:
                items.append(Item("risk", a, (s,), int(events[a][s]),
                                  int(sizes[a][s]), f"arm{a} stratum{s} events"))
    return TableSpec(K, n, items, tuple(target), stratifier_timing, name=name)


# ---------------------------------------------------------------------------
# JSON interface

def spec_from_dict(d) -> TableSpec:
    """Build a TableSpec from the JSON schema in docs/table_spec.schema.json."""
    strata = list(d["strata"])
    pos = {s: i for i, s in enumerate(strata)}
    arms = {"control": 0, "treatment": 1}
    n = (int(d["arm_n"]["control"]), int(d["arm_n"]["treatment"]))
    items = []
    for it in d["items"]:
        a = arms[it["arm"]]
        S = tuple(pos[s] for s in it["strata"])
        denom = int(it.get("denom", n[a]))
        items.append(Item(it["kind"], a, S, int(it["count"]), denom,
                          it.get("label", f"{it['arm']} {it['kind']} {'+'.join(it['strata'])}")))
    return TableSpec(len(strata), n, items, tuple(pos[s] for s in d["target"]),
                     d.get("stratifier_timing", "baseline"), d.get("event_label", "event"),
                     d.get("name", ""), dict(source=d.get("source", "")))


def audit_table(spec: TableSpec, alpha: float = 0.05, delta: float = 0.0) -> dict:
    """Traceable report: both outputs, item intervals and diagnostics."""
    idb = identification_bounds(spec, delta)
    cs = projection_confidence_set(spec, alpha, delta)
    m = max(len(spec.items), 1)
    def r(x):
        return None if (x is None or not math.isfinite(x)) else round(float(x), 6)
    return {
        "name": spec.name, "event": spec.event_label,
        "estimand": "risk difference P(Y=1|X in T,A=1) - P(Y=1|X in T,A=0); "
                    "negative = lower event risk under treatment",
        "target_strata": list(spec.target),
        "identification_only": {"status": idb.status.value, "lo": r(idb.lo), "hi": r(idb.hi),
                                "detail": idb.detail,
                                "warning": "no sampling uncertainty; not an inferential statement"},
        "uncertainty_aware": {"status": cs.status.value, "lo": r(cs.lo), "hi": r(cs.hi),
                              "level": cs.level, "detail": cs.detail},
        "reconstructed_target_counts": reconstructed_counts(spec) if spec.check() is None else None,
        "items": [{"label": it.label, "kind": it.kind, "arm": it.arm, "strata": list(it.strata),
                   "count": it.count, "denom": it.denom,
                   "cp_interval": [r(v) for v in clopper_pearson(it.count, it.denom, alpha / m)]}
                  for it in spec.items],
        "not_addressed": ["transport to a target population differing from the trial",
                          "effect modification within the target stratum",
                          "clinical utility and patient preferences"],
    }
