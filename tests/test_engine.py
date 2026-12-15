"""Checks the engine against the framework's own illustration (para 2.3.5) and the eight worked examples (Ch. 4)."""
import pytest

from qra.engine import E4_PATHS, derive_weights, e4_band, evaluate_portfolio, new_assessment, new_unit
from qra.examples import EXAMPLES, demo_bank, example_assessment


def test_profile_weights_illustration():
    w, _, warn = derive_weights({"digital_first": True, "systemic": True, "vendor_heavy": True})
    assert [w[p] for p in ("E1", "E2", "E3", "E4", "E5", "E6")] == [24, 19, 14, 10, 19, 14]
    assert [w[p] for p in ("M1", "M2", "M3", "M4", "M5", "M6")] == [22, 13, 18, 17, 13, 17]
    assert [w[p] for p in ("S1", "S2", "S3", "S4", "S5", "S6")] == [18, 18, 23, 14, 14, 13]
    assert not warn


def test_all_profiles_within_permitted_ranges():
    import itertools
    from qra.framework import PROFILE_ATTRIBUTES
    keys = list(PROFILE_ATTRIBUTES)
    for combo in itertools.product([False, True], repeat=len(keys)):
        w, _, warn = derive_weights(dict(zip(keys, combo)))
        assert not warn, (combo, warn)
        for f in "EMS":
            assert sum(v for p, v in w.items() if p.startswith(f)) == 100


@pytest.mark.parametrize("key", list(EXAMPLES))
def test_worked_example(key):
    ex = EXAMPLES[key]["expected"]
    res = evaluate_portfolio(example_assessment(key))
    r = next(iter(res["results"].values()))
    # The December 2026 framework prints factor scores and the QRS rounded half up to one decimal
    for f in "EMS":
        assert r["factors_1dp"][f] == ex[f], f
    assert r["qrs_1dp"] == ex["Q"]
    assert r["final_category"] == ex["cat"]
    assert set(r["indicators"]) == ex["ind"]
    assert set(r["overrides"]) == ex["ov"]
    assert r["quick_win"] == ex.get("quick_win", False)
    assert r["gate"] == ex.get("gate")


def test_boundary_rule_example_45():
    r = next(iter(evaluate_portfolio(example_assessment("4.5"))["results"].values()))
    assert r["score_category"] == 2 and r["boundary_raised"] and r["final_category"] == 1


def test_timing_gate_latest_start():
    r = next(iter(evaluate_portfolio(example_assessment("4.8"))["results"].values()))
    assert r["latest_start"] == 2027


def test_unknown_defaults_score_100():
    a = new_assessment()
    a["units"] = [new_unit("blank")]
    r = next(iter(evaluate_portfolio(a)["results"].values()))
    assert r["qrs_1dp"] == 100.0 and r["final_category"] == 1 and r["completeness"] == 0


def test_grade_c_adds_20_and_application_gate():
    a = example_assessment("4.8")
    u = a["units"][0]
    u["params"]["E5"]["h"] = {"symmetric_only": True}
    u["params"]["E5"]["score"] = 10
    r = next(iter(evaluate_portfolio(a)["results"].values()))
    assert r["gate"] == "Application gate" and r["final_category"] == 4
    u["params"]["E5"]["grade"] = "C"  # 10 + 20 = 30 -> gate no longer met
    r = next(iter(evaluate_portfolio(a)["results"].values()))
    assert r["params"]["E5"]["effective"] == 30 and r["gate"] != "Application gate"


def test_mii_override_and_sensitivity():
    a = example_assessment("4.8")
    a["units"][0]["mii_core"] = True
    r = next(iter(evaluate_portfolio(a)["results"].values()))
    assert r["final_category"] == 1 and r["gate"] is None  # timing gate not applied under an override


def test_shared_trust_propagation():
    a = demo_bank()
    idp = new_unit("Identity provider")
    idp["shared_trust_kind"] = "Identity provider"
    for p in idp["params"].values():
        p.update(grade="A", score=10, band=0)
    idp["params"]["E2"]["h"] = {"years": 1}
    idp["params"]["E5"]["h"] = {"purposes": ["P2"]}
    idp["params"]["E5"]["score"] = 30
    idp["params"]["E6"]["h"] = {"months": 6}
    a["units"].append(idp)
    a["units"][0]["depends_on"].append(idp["id"])  # retail banking (Category I) depends on the IdP
    r = evaluate_portfolio(a)["results"][idp["id"]]
    assert r["final_category"] == 1 and r["qrac"]


def test_control_gap_a_excluded():
    a = example_assessment("4.1")
    a["units"][0]["control_gaps"]["a"] = True
    r = next(iter(evaluate_portfolio(a)["results"].values()))
    assert r["excluded"]


def test_existing_exposure_bands_table_16():
    internet, partner = E4_PATHS[2], E4_PATHS[1]
    years = (0, 1, 3, 4, 10, 11)
    assert [e4_band(dict(path=internet, years=y)) for y in years] == [0, 2, 2, 3, 3, 4]
    assert [e4_band(dict(path=partner, years=y)) for y in years] == [0, 1, 1, 2, 2, 3]


def test_half_up_rounding_example_42():
    r = next(iter(evaluate_portfolio(example_assessment("4.2"))["results"].values()))
    assert r["factors"]["M"] == pytest.approx(75.25) and r["factors_1dp"]["M"] == 75.3
