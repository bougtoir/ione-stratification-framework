"""Tests for ione.inference against independent closed-form references
(written without the LP) and against brute-force enumeration."""
import itertools
import math

import pytest

from ione.inference import (Item, Status, TableSpec, clopper_pearson,
                            identification_bounds, projection_confidence_set,
                            ratio_sign, spec_from_counts)

SIZES = [[683, 2604, 1034], [324, 1279, 501]]     # RECOVERY: IMV, O2, noO2
EVENTS = [[283, 682, 145], [95, 298, 89]]


def closed_form_arm(sizes, events, reported, k):
    """Bounds on events/size in stratum k when all sizes are known, event
    counts are reported for strata in ``reported`` and the arm total is known."""
    if k in reported:
        return events[k] / sizes[k], events[k] / sizes[k]
    rem = sum(events) - sum(events[s] for s in reported)
    other = sum(sizes[s] for s in range(len(sizes)) if s not in reported and s != k)
    return max(0, rem - other) / sizes[k], min(sizes[k], rem) / sizes[k]


@pytest.mark.parametrize("reported", [(), (0,), (1,), (0, 1)])
@pytest.mark.parametrize("k", [0, 1, 2])
def test_identification_matches_closed_form(reported, k):
    rep = dict(totals=True, sizes=True, events_of=tuple(s for s in reported if s != k))
    sp = spec_from_counts(SIZES, EVENTS, rep, (k,))
    r = identification_bounds(sp)
    lo0, hi0 = closed_form_arm(SIZES[0], EVENTS[0], rep["events_of"], k)
    lo1, hi1 = closed_form_arm(SIZES[1], EVENTS[1], rep["events_of"], k)
    assert r.lo == pytest.approx(lo1 - hi0, abs=1e-9)
    assert r.hi == pytest.approx(hi1 - lo0, abs=1e-9)


def test_l3_point_identified_crude_rd():
    sp = spec_from_counts(SIZES, EVENTS, dict(sizes=True, events_of=(2,)), (2,))
    r = identification_bounds(sp)
    rd = 89 / 501 - 145 / 1034
    assert r.lo == pytest.approx(rd) and r.hi == pytest.approx(rd)
    assert r.status is Status.IDENTIFICATION_ONLY_POSITIVE
    assert r.level is None


def test_projection_l3_only_equals_bonferroni_cp_difference():
    items = [Item("risk", 1, (2,), 89, 501), Item("risk", 0, (2,), 145, 1034)]
    sp = TableSpec(3, (4321, 2104), items, (2,))
    r = projection_confidence_set(sp, alpha=0.05)
    l1, h1 = clopper_pearson(89, 501, 0.025)
    l0, h0 = clopper_pearson(145, 1034, 0.025)
    assert r.lo == pytest.approx(l1 - h0, abs=1e-7)
    assert r.hi == pytest.approx(h1 - l0, abs=1e-7)
    assert r.status is Status.AMBIGUOUS


def test_projection_contains_identified_set():
    for rep in (dict(totals=True, sizes=True),
                dict(totals=True, sizes=True, events_of=(0,)),
                dict(totals=True, sizes=True, events_of=(0, 1))):
        sp = spec_from_counts(SIZES, EVENTS, rep, (2,))
        a, b = identification_bounds(sp), projection_confidence_set(sp)
        assert b.lo <= a.lo + 1e-9 and a.hi <= b.hi + 1e-9


def test_randomization_restriction_never_widens():
    sp = spec_from_counts(SIZES, EVENTS, dict(totals=True, sizes=True, events_of=(0,)), (2,))
    a = projection_confidence_set(sp, randomized=True)
    b = projection_confidence_set(sp, randomized=False)
    assert b.lo <= a.lo + 1e-9 and a.hi <= b.hi + 1e-9


def brute_force_arm(sizes, total, k):
    """Enumerate integer event allocations consistent with the arm total."""
    vals = []
    for e in itertools.product(*[range(n + 1) for n in sizes]):
        if sum(e) == total:
            vals.append(e[k] / sizes[k])
    return min(vals), max(vals)


@pytest.mark.parametrize("sizes,total", [((3, 4, 2), 5), ((5, 1, 3), 1), ((2, 2, 2), 6), ((4, 3), 0)])
def test_identification_matches_integer_enumeration(sizes, total):
    K = len(sizes)
    events = [0] * K
    events[0] = min(total, sizes[0]); rest = total - events[0]
    for s in range(1, K):
        events[s] = min(rest, sizes[s]); rest -= events[s]
    sp = spec_from_counts([list(sizes), list(sizes)], [events, events],
                          dict(totals=True, sizes=True), (K - 1,))
    r = identification_bounds(sp)
    lo, hi = brute_force_arm(sizes, total, K - 1)
    assert r.arm_bounds[1][0] == pytest.approx(lo) and r.arm_bounds[1][1] == pytest.approx(hi)


def test_zero_events_and_boundary():
    sizes = [[50, 950], [50, 950]]
    events = [[0, 10], [0, 12]]
    sp = spec_from_counts(sizes, events, dict(sizes=True, events_of=(0,)), (0,))
    r = projection_confidence_set(sp)
    assert r.status is Status.AMBIGUOUS and r.lo < 0 < r.hi
    assert identification_bounds(sp).lo == 0.0


def test_inconsistent_report_is_infeasible():
    items = [Item("events", 1, (0, 1), 10, 100), Item("size", 1, (0,), 5, 100),
             Item("risk", 1, (1,), 0, 95), Item("risk", 1, (0,), 0, 5),
             Item("events", 0, (0, 1), 10, 100)]
    r = identification_bounds(TableSpec(2, (100, 100), items, (0,)))
    assert r.status is Status.INFEASIBLE and math.isnan(r.lo)


def test_post_treatment_stratifier_unsupported():
    sp = spec_from_counts(SIZES, EVENTS, dict(sizes=True, events_of=(2,)), (2,),
                          stratifier_timing="post_randomization")
    assert identification_bounds(sp).status is Status.UNSUPPORTED
    assert projection_confidence_set(sp).status is Status.UNSUPPORTED


def test_ratio_sign_only():
    out = ratio_sign(21, 12)
    assert out["status"] is Status.AMBIGUOUS and out["rd_magnitude"] == "UNSUPPORTED"
    assert ratio_sign(35, 6)["status"] is Status.INFERENTIALLY_SUPPORTED_NEGATIVE


def test_k4_target_union_of_strata():
    sizes = [[100, 200, 300, 400], [100, 200, 300, 400]]
    events = [[10, 30, 60, 100], [8, 20, 66, 90]]
    sp = spec_from_counts(sizes, events, dict(sizes=True, events_of=(0, 1)), (0, 1))
    r = identification_bounds(sp)
    assert r.lo == pytest.approx(28 / 300 - 40 / 300)


def test_cli_infer_json(tmp_path, capsys):
    import json
    from ione.cli import main
    rc = main(["infer", "--json", "examples/recovery_noO2_L3.json"])
    out = json.loads(capsys.readouterr().out)
    assert rc == 0
    assert out["identification_only"]["status"] == "IDENTIFICATION_ONLY_POSITIVE"
    assert out["uncertainty_aware"]["status"] == "AMBIGUOUS"
    assert out["reconstructed_target_counts"] == [[145, 1034], [89, 501]]


def test_solver_failure_abstains(monkeypatch):
    import ione.inference as inf
    from types import SimpleNamespace
    spec = inf.spec_from_counts([[100, 50], [100, 50]], [[10, 8], [12, 4]],
                                dict(sizes=True, totals=True), target=[1])
    monkeypatch.setattr(inf, "linprog", lambda *a, **k: SimpleNamespace(status=4, x=None, fun=None))
    assert inf.identification_bounds(spec).status == inf.Status.SOLVER_FAILURE
    assert inf.projection_confidence_set(spec, 0.05).status == inf.Status.SOLVER_FAILURE


def test_risk_denominator_used_as_stratum_size():
    import ione.inference as inf
    # sizes only via risk denominators; target = stratum 1 via subtraction
    items = []
    for a, (n, e_tot, n0, e0) in enumerate([(200, 30, 120, 10), (200, 20, 120, 12)]):
        items.append(inf.Item("events", a, (0, 1), e_tot, n))
        items.append(inf.Item("risk", a, (0,), e0, n0))
    spec = inf.TableSpec(2, (200, 200), items, (1,))
    r = inf.identification_bounds(spec)
    assert r.lo == pytest.approx(r.hi) == pytest.approx(8 / 80 - 20 / 80)


def test_inconsistent_counts_infeasible_for_inference_too():
    import ione.inference as inf
    items = [inf.Item("events", 0, (0, 1, 2), 5, 300), inf.Item("events", 1, (0, 1, 2), 5, 300),
             inf.Item("risk", 0, (0, 1), 9, 200), inf.Item("risk", 1, (1, 2), 3, 200)]
    spec = inf.TableSpec(3, (300, 300), items, (1,))
    assert inf.identification_bounds(spec).status == inf.Status.INFEASIBLE
    assert inf.projection_confidence_set(spec).status == inf.Status.INFEASIBLE


def test_zero_target_in_one_arm_still_gives_confidence_set():
    import ione.inference as inf
    spec = inf.spec_from_counts([[100, 0], [90, 10]], [[10, 0], [9, 2]],
                                dict(totals=True, sizes=True), target=[1])
    r = inf.projection_confidence_set(spec)
    assert r.status != inf.Status.INFEASIBLE


def test_conflicting_risk_denominators_infeasible():
    import ione.inference as inf
    items = []
    for a in (0, 1):
        items += [inf.Item("events", a, (0, 1), 20, 200),
                  inf.Item("risk", a, (0,), 5, 50), inf.Item("risk", a, (0,), 10, 100)]
    spec = inf.TableSpec(2, (200, 200), items, (1,))
    assert inf.identification_bounds(spec).status == inf.Status.INFEASIBLE
    assert inf.projection_confidence_set(spec).status == inf.Status.INFEASIBLE


def test_risk_denominator_above_arm_size_infeasible_not_crash():
    import ione.inference as inf
    items = [inf.Item("events", 0, (0, 1), 20, 200), inf.Item("events", 1, (0, 1), 20, 200),
             inf.Item("risk", 0, (0,), 5, 250), inf.Item("risk", 1, (0,), 5, 50)]
    spec = inf.TableSpec(2, (200, 200), items, (1,))
    assert inf.identification_bounds(spec).status == inf.Status.INFEASIBLE
    assert inf.projection_confidence_set(spec).status == inf.Status.INFEASIBLE
