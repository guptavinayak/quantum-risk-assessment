"""
Scoring engine for QRA-S. Pure functions, no Streamlit, so it can be unit-tested and reused.

Every place where the framework text had to be interpreted is marked "INTERPRETATION" and listed in
INTERPRETATIONS below, which the app and README display.
"""
from __future__ import annotations

import copy
import math
import uuid
from fractions import Fraction

from .framework import (BANDS, BOUNDARY_WINDOW, CATEGORY_THRESHOLDS, COMPLETENESS_THRESHOLD, FACTOR_EXPONENTS,
                        FACTOR_PARAMS, HNDL_PURPOSES, PARAM_ORDER, PARAMETERS, PROFILE_ATTRIBUTES, PURPOSES,
                        QUICK_WIN, SHARED_TRUST_KINDS, TNFL_PURPOSES, DEFAULT_PLANNING_YEAR)

INTERPRETATIONS = [
    ("Lead time (E6) completion year",
     "Expected completion year = current year + elapsed time rounded UP to whole years (e.g. 6 months in 2026 -> "
     "2027, as in worked example 4.6). Bands use margin = planning year - completion year: >=4 -> up to 20; 2-3 -> "
     "21-40; 0-1 -> 41-60; -1 to -2 -> 61-80; < -2 -> 81-100. This reproduces all eight worked examples."),
    ("Category thresholds",
     "The Quantum Risk Score is rounded to one decimal before it is compared with 78.0 / 45.0 / 20.0, matching the "
     "ranges in Table 4 (e.g. 45.0 to 77.9)."),
    ("Boundary rule window",
     "'Within two points below a category threshold' is taken as threshold - 2.0 <= score < threshold. A flagged "
     "score with at least one indicator moves up one category only."),
    ("TNFL purposes",
     "'A signature or certificate purpose' is taken as P4 (signatures with legal or financial reliance) and P6 "
     "(certificate issuance), the two purposes Annexure A marks as trust-now-forge-later. P5 (code signing) is "
     "'attack while trusted' and does not set TNFL. HNDL purposes are P1, P3 and P7 as the framework lists them."),
    ("Indicators use evidence-adjusted scores",
     "Indicator, override, gate and quick-win thresholds are tested on the score after the evidence-grade "
     "treatment (Grade C +20, Unknown = 100), which keeps uncertainty on the side of caution (para 2.5)."),
    ("Timing gate inputs",
     "Current year + remediation months / 12 + endurance years < planning year. Permanent endurance never "
     "passes the gate. If Endurance or Lead time is graded Unknown, or no completion date can be estimated, the "
     "timing gate is not applied (conservative). Latest start year = planning year - remediation time - endurance, "
     "rounded down."),
    ("Ecosystem indicator",
     "Set when Control of the fix is 80 or above AND the assessor records that an ecosystem body governs the "
     "specification. Worked examples 4.2 and 4.5 (M1 = 95 and 96, governed by a depository / card schemes) do not "
     "list it; the app follows the definition in Table 8 and sets it. It only matters through the boundary rule, "
     "so the categories of those examples are unchanged."),
    ("Application of cryptography (E5) with no purpose recorded",
     "If no purpose is recorded and the unit is not marked symmetric-only / remediated, E5 is treated as Unknown "
     "(100) rather than as 'symmetric only', so an unanswered question can never trigger the application gate."),
    ("Application gate for field hardware, shared trust services and MII core functions",
     "Para 2.4.6: such a unit is only placed in Category IV by the application gate if E5 is evidenced at Grade A; "
     "otherwise it is assessed in full."),
    ("Shared trust service override",
     "Applied to units typed as a root/issuing CA, HSM estate, identity provider or key management service, and to "
     "any unit whose Network of dependents is 80 or above. The minimum category is the higher of Category II and "
     "the highest category of any unit that declares a dependency on it; this is propagated until stable."),
    ("External readiness (M6) helper",
     "Stage 3/4 with only partial verification is placed in 41-60 ('verification is partial'). An unverifiable "
     "stage is treated as stage 1 (para 2.6). Where bands overlap the higher band is used, per the note in 3.3.6."),
    ("Planning-year sensitivity (Z = 2033)",
     "When Z changes, the Lead time band is re-derived and the assessor's score keeps the same position within the "
     "new band (e.g. 55 in 41-60 becomes 35 in 21-40). All other answers are unchanged."),
    ("Permitted weight ranges",
     "Weights derived by Table 6 always fall within the permitted ranges; the app checks this and warns if a "
     "future rule change ever breaks it. Regulator-directed weight adjustments are not modelled."),
    ("Control gap (a)",
     "A unit recorded under para 1.3(a) (customer data without cryptography) is referred to cyber risk management "
     "and not scored until cryptography is introduced. Gaps (b) and (c) are recorded and the unit stays in QRA-S."),
    ("Overrides that do not change the category",
     "Where an override's minimum is already met, the app records it as applying with the category unchanged. "
     "For example, 4.1 (Network of dependents 95) and 4.4 (80) meet the shared trust service condition, and 4.2, "
     "4.3 and 4.6 meet the forgery or harvest exposure conditions; the PDF text says 'no override applies' for "
     "these, meaning none changes the category. Shared-trust units are also listed as QRA-C candidates."),
    ("Worked example 4.4",
     "The PDF summary table shows '78.4, I (boundary rule)' but 78.4 is already in the Category I range, as the "
     "example's own text says. The app reports Category I by score."),
    ("Worked example 4.2",
     "The PDF lists the HNDL indicator, which needs a confidentiality purpose, but records only P4. The example "
     "data in this app adds P1 (TLS on the client mobile/web channels described under Route) so that the "
     "indicators match. This does not change the E5 band."),
]


# ---------------------------------------------------------------------------
# Data model helpers
# ---------------------------------------------------------------------------
def band_of(score: float) -> int:
    for i, (lo, hi) in enumerate(BANDS):
        if score <= hi:
            return i
    return 4


def band_mid(b: int) -> int:
    lo, hi = BANDS[b]
    return (lo + hi) // 2


def new_param() -> dict:
    return dict(band=4, score=90, grade="U", reason="", evidence="", helper=False, h={})


def new_unit(name: str = "New assessment unit") -> dict:
    return dict(
        id=uuid.uuid4().hex[:8], name=name, description="", unit_type="Application",
        shared_trust_kind=SHARED_TRUST_KINDS[0], field_hardware=False, mii_core=False,
        regulator_designated=False, depends_on=[],
        application_owner="", business_owner="", vendor_owner="", answered_by="", reviewed_by="", review_date="",
        control_gaps={"a": False, "b": False, "c": False}, control_gap_notes="",
        reissuance_floor="", notes="",
        params={p: new_param() for p in PARAM_ORDER},
    )


def new_assessment() -> dict:
    return dict(
        institution="", assessment_date="", assessor="", approved_by="",
        current_year=2026, planning_year=DEFAULT_PLANNING_YEAR,
        profile={k: False for k in PROFILE_ATTRIBUTES},
        units=[],
    )


# ---------------------------------------------------------------------------
# Profile weights (para 2.3.5)
# ---------------------------------------------------------------------------
def derive_weights(profile: dict) -> tuple[dict, dict, list]:
    """Return (profile_weights, raised_weights, warnings)."""
    raised = {p: PARAMETERS[p]["weight"] for p in PARAM_ORDER}
    for attr, on in profile.items():
        if on and attr in PROFILE_ATTRIBUTES:
            for p, pts in PROFILE_ATTRIBUTES[attr]["raises"].items():
                raised[p] += pts
    weights, warnings = {}, []
    for f, plist in FACTOR_PARAMS.items():
        total = sum(raised[p] for p in plist)
        exact = {p: Fraction(raised[p] * 100, total) for p in plist}
        floor = {p: math.floor(exact[p]) for p in plist}
        left = 100 - sum(floor.values())
        order = sorted(plist, key=lambda p: (-(exact[p] - floor[p]), plist.index(p)))
        for p in order[:left]:
            floor[p] += 1
        weights.update(floor)
    for p in PARAM_ORDER:
        lo, hi = PARAMETERS[p]["range"]
        if not lo <= weights[p] <= hi:
            warnings.append(f"{p} {PARAMETERS[p]['name']}: weight {weights[p]} is outside the permitted range "
                            f"{lo}-{hi}%")
    return weights, raised, warnings


# ---------------------------------------------------------------------------
# Band helpers (derive a band from the facts the criteria are written in)
# ---------------------------------------------------------------------------
def e2_band(h: dict):
    if h.get("permanent"):
        return 4
    y = h.get("years")
    if y is None:
        return None
    return 4 if y >= 10 else 3 if y >= 7 else 2 if y >= 4 else 1 if y >= 2 else 0


def e3_band(h: dict):
    if h.get("most_concentrated"):
        return 4
    s = max(float(h.get("customer_share") or 0), float(h.get("value_share") or 0))
    if s >= 50:
        return 4
    if s >= 25 or h.get("high_value_per_record"):
        return 3
    return 2 if s >= 5 else 1 if s >= 1 else 0


E4_PATHS = ["Internal only", "Partner, vendor or cloud networks", "Public internet",
            "Archives already held by third parties"]


def e4_band(h: dict):
    path = h.get("path", E4_PATHS[2])
    y = float(h.get("years") or 0)
    if path == E4_PATHS[3]:
        return 4
    if path == E4_PATHS[0] or y < 1:
        return 0
    if path == E4_PATHS[2]:
        return 4 if y >= 10 else 3 if y >= 3 else 2
    # partner networks
    return 3 if y > 10 else 2 if y >= 3 else 1


def e5_band(h: dict):
    if h.get("symmetric_only") or h.get("all_remediated"):
        return 0
    purposes = h.get("purposes") or []
    if not purposes:
        return None
    return max(PURPOSES[p]["band"] for p in purposes)


def completion_year(current_year: int, months) -> int:
    return int(current_year + math.ceil(float(months) / 12.0))


def e6_band(h: dict, current_year: int, planning_year: int):
    if h.get("no_estimate"):
        return 4
    m = h.get("months")
    if m is None:
        return None
    margin = planning_year - completion_year(current_year, m)
    if margin >= 4:
        return 0
    if margin >= 2:
        return 1
    if margin >= 0:
        return 2
    if margin >= -2:
        return 3
    return 4


M5_WINDOWS = ["Monthly or more frequent", "Quarterly", "Half-yearly", "Annual"]
M5_APPROVALS = ["Internal approval only", "Regulatory notification required",
                "Recertification by a payment network, card scheme, exchange or depository"]


def m5_band(h: dict):
    n = int(h.get("integrations") or 0)
    nb = 0 if n <= 4 else 1 if n <= 19 else 2 if n <= 50 else 3
    wb = {0: 0, 1: 2, 2: 3, 3: 4}[M5_WINDOWS.index(h.get("window", M5_WINDOWS[0]))]
    ab = {0: 0, 1: 3, 2: 4}[M5_APPROVALS.index(h.get("approval", M5_APPROVALS[0]))]
    cb = 4 if h.get("core_platform") else 0
    b = max(nb, wb, ab, cb)
    if b == 0 and not h.get("rollback"):
        b = 1
    return b


M6_VERIFY = ["Complete (all of para 2.6)", "Partial", "Cannot verify"]


def m6_band(h: dict):
    if h.get("in_house"):
        return 0
    stage = int(h.get("stage", 0))
    verify = h.get("verification", M6_VERIFY[2])
    if h.get("end_of_life") or stage == 0:
        return 4
    if h.get("sensitive_exchange") and verify == M6_VERIFY[2]:
        return 4
    eff = stage if verify != M6_VERIFY[2] else 1  # unverifiable stage treated as stage 1 (para 2.6)
    if eff >= 3:
        return 0 if verify == M6_VERIFY[0] else 2
    if eff == 2:
        if not h.get("leverage"):
            return 3
        if h.get("date_within_lead_time") and verify == M6_VERIFY[0]:
            return 1
        return 2
    return 3


def s2_band(h: dict):
    if h.get("mii_settlement"):
        return 4
    if h.get("no_funds"):
        return 0
    nw = float(h.get("net_worth") or 0)
    if nw <= 0:
        return None
    pct = float(h.get("weekly_loss") or 0) / nw * 100
    return 4 if pct >= 1 else 3 if pct >= 0.5 else 2 if pct >= 0.1 else 1 if pct >= 0.01 else 0


ALWAYS_DERIVED = {"E2", "E5", "E6"}
OPTIONAL_HELPERS = {"E3": e3_band, "E4": e4_band, "M5": m5_band, "M6": m6_band, "S2": s2_band}


def param_band(pid: str, prm: dict, current_year: int, planning_year: int):
    h = prm.get("h") or {}
    if pid == "E2":
        return e2_band(h)
    if pid == "E5":
        return e5_band(h)
    if pid == "E6":
        return e6_band(h, current_year, planning_year)
    if pid in OPTIONAL_HELPERS and prm.get("helper"):
        return OPTIONAL_HELPERS[pid](h)
    return prm.get("band")


def fit_score(score, stored_band, band) -> int:
    """Keep the assessor's score; if the band has moved, keep its position within the band."""
    lo, hi = BANDS[band]
    if score is not None and lo <= score <= hi:
        return int(score)
    if score is None or stored_band is None:
        return band_mid(band)
    slo, _ = BANDS[stored_band] if 0 <= stored_band <= 4 else BANDS[band_of(score)]
    return int(min(hi, lo + max(0, score - slo)))


def effective(score, grade):
    if grade == "U" or score is None:
        return 100
    if grade == "C":
        return min(100, score + 20)
    return score


# ---------------------------------------------------------------------------
# Unit evaluation
# ---------------------------------------------------------------------------
def category_from_score(q: float) -> int:
    if q >= CATEGORY_THRESHOLDS[1]:
        return 1
    if q >= CATEGORY_THRESHOLDS[2]:
        return 2
    if q >= CATEGORY_THRESHOLDS[3]:
        return 3
    return 4


def roman(c: int) -> str:
    return {1: "I", 2: "II", 3: "III", 4: "IV"}[c]


def evaluate_unit(unit: dict, weights: dict, current_year: int, planning_year: int) -> dict:
    r = dict(id=unit["id"], name=unit["name"], unit_type=unit.get("unit_type"), notes=[], rules=[],
             params={}, indicators=[], excluded=False)
    if unit.get("control_gaps", {}).get("a"):
        r.update(excluded=True, status="Referred to cyber risk management under para 1.3(a); not scored until "
                                       "cryptography is introduced", final_category=None)
        return r

    P = unit["params"]
    for pid in PARAM_ORDER:
        prm = P[pid]
        b = param_band(pid, prm, current_year, planning_year)
        grade = prm.get("grade", "U")
        if b is None:
            score, eff, note = None, 100, "Insufficient input to set the band; scored as Unknown (100)"
        else:
            score = fit_score(prm.get("score"), prm.get("band"), b)
            eff = effective(score, grade)
            note = ""
        w = weights[pid]
        r["params"][pid] = dict(band=b, score=score, grade=grade, effective=eff, weight=w,
                                contribution=w * eff / 100.0, note=note, reason=prm.get("reason", ""),
                                evidence=prm.get("evidence", ""))
    eff = {p: r["params"][p]["effective"] for p in PARAM_ORDER}
    factors = {f: sum(r["params"][p]["contribution"] for p in FACTOR_PARAMS[f]) for f in "EMS"}
    factors = {f: max(1.0, v) for f, v in factors.items()}
    qrs = 1.0
    for f, x in FACTOR_EXPONENTS.items():
        qrs *= factors[f] ** x
    q1 = round(qrs + 1e-9, 1)
    r.update(factors=factors, qrs=qrs, qrs_1dp=q1)

    graded_ab = sum(1 for p in PARAM_ORDER if P[p].get("grade") in ("A", "B") and r["params"][p]["band"] is not None)
    r["completeness"] = graded_ab / len(PARAM_ORDER)

    # --- indicators (para 2.4.2)
    purposes = set((P["E5"].get("h") or {}).get("purposes") or [])
    ind = []
    if eff["E1"] >= 80 and eff["E2"] >= 80 and purposes & HNDL_PURPOSES:
        ind.append("HNDL")
    if eff["S6"] >= 80 and eff["E2"] >= 80 and purposes & TNFL_PURPOSES:
        ind.append("TNFL")
    if eff["M2"] >= 80:
        ind.append("Fleet")
    if eff["M1"] >= 80 and (P["M1"].get("h") or {}).get("ecosystem"):
        ind.append("Ecosystem")
    r["indicators"] = ind

    shared_kind = unit.get("shared_trust_kind", SHARED_TRUST_KINDS[0])
    is_shared = shared_kind != SHARED_TRUST_KINDS[0] or eff["M4"] >= 80
    r["shared_trust"] = is_shared
    special = is_shared or unit.get("field_hardware") or unit.get("mii_core")

    # --- 1. application gate (para 2.4.6: tested first)
    r["gate"] = None
    if eff["E5"] <= 20:
        if special and P["E5"].get("grade") != "A":
            r["notes"].append("E5 appears to meet the application gate, but this is a field-hardware / shared trust "
                              "/ MII unit and E5 is not confirmed with Grade A evidence, so it is assessed in full "
                              "(para 2.4.6).")
        else:
            r.update(gate="Application gate", score_category=4, final_category=4, boundary_flag=False,
                     boundary_raised=False, overrides=[], quick_win=False, latest_start=None)
            r["rules"].append("Application gate: symmetric cryptography and hash functions only, or remediated "
                              "(E5 <= 20). Category IV; QRS, overrides and timing gate not applied.")
            r["qrac"] = bool(unit.get("regulator_designated"))
            return r

    # --- 2. category from score + boundary rule
    cat = category_from_score(q1)
    r["score_category"] = cat
    flag, raised = False, False
    for c_above, t in ((1, CATEGORY_THRESHOLDS[1]), (2, CATEGORY_THRESHOLDS[2]), (3, CATEGORY_THRESHOLDS[3])):
        if t - BOUNDARY_WINDOW <= q1 < t:
            flag = True
            if ind:
                cat = c_above
                raised = True
                r["rules"].append(f"Boundary rule: {q1:.1f} is within two points below {t:.1f} and indicator(s) "
                                  f"{', '.join(ind)} set; moved up to Category {roman(c_above)}.")
            else:
                r["rules"].append(f"Boundary flag: {q1:.1f} is within two points below {t:.1f}; no indicator set, "
                                  f"category unchanged.")
    r.update(boundary_flag=flag, boundary_raised=raised)

    # --- 3. overrides (para 2.4.3)
    ov = []
    if "HNDL" in ind and eff["S1"] >= 80:
        ov.append(("Harvest exposure", 2))
    if "TNFL" in ind:
        ov.append(("Forgery exposure", 2))
    if "Fleet" in ind:
        ov.append(("Field hardware", 2))
    if is_shared:
        ov.append(("Shared trust service", 2))
    if unit.get("mii_core"):
        ov.append(("Market infrastructure core function", 1))
    r["overrides"] = [o[0] for o in ov]
    final = cat
    for name, mn in ov:
        if mn < final:
            r["rules"].append(f"{name} override sets a minimum of Category {roman(mn)}; category raised from "
                              f"{roman(final)}.")
            final = mn
        else:
            r["rules"].append(f"{name} override (minimum Category {roman(mn)}) applies; category unchanged.")
    if "Field hardware" in r["overrides"]:
        r["notes"].append("Field hardware: enter the reissuance or refresh cycle as the floor of the remediation "
                          "schedule" + (f" (recorded: {unit.get('reissuance_floor')})."
                                        if unit.get("reissuance_floor") else "."))

    # --- 4. timing gate (tested last; not for units covered by an override)
    h2, h6 = P["E2"].get("h") or {}, P["E6"].get("h") or {}
    r["latest_start"] = None
    timing_ok = (P["E2"].get("grade") != "U" and P["E6"].get("grade") != "U" and not h6.get("no_estimate")
                 and h6.get("months") is not None and (h2.get("years") is not None or h2.get("permanent")))
    if timing_ok and not h2.get("permanent"):
        t_rem = float(h6["months"]) / 12.0
        endurance = float(h2["years"])
        end = current_year + t_rem + endurance
        latest = math.floor(planning_year - t_rem - endurance + 1e-9)
        r["latest_start"] = latest
        r["timing_end"] = end
        if end < planning_year:
            if ov:
                r["rules"].append("Timing gate condition met, but an override applies, so the timing gate is not "
                                  "applied (para 2.4.6).")
            else:
                final = 4
                r["gate"] = "Timing gate"
                r["rules"].append(f"Timing gate: {current_year} + {t_rem:g} yr to remediate + {endurance:g} yr "
                                  f"endurance = {end:g}, before the planning year {planning_year}. Category IV; begin "
                                  f"remediation by {latest}.")
    elif not timing_ok:
        r["notes"].append("Timing gate not tested: endurance or remediation time is Unknown / not estimable.")

    r["final_category"] = final
    r["quick_win"] = (r["gate"] is None and round(factors["E"], 1) >= QUICK_WIN["exposure_min"]
                      and round(factors["S"], 1) >= QUICK_WIN["severity_min"]
                      and round(factors["M"], 1) <= QUICK_WIN["remediation_max"])
    if r["quick_win"]:
        r["rules"].append("Quick win: Exposure and Severity 75 or above, Remediation 40 or below; may be remediated "
                          "first without changing its category (para 2.4.5).")
    r["qrac"] = final in (1, 2) or is_shared or bool(unit.get("mii_core")) or bool(unit.get("regulator_designated"))
    return r


def evaluate_portfolio(assessment: dict, planning_year: int | None = None) -> dict:
    Z = planning_year or assessment["planning_year"]
    cy = assessment["current_year"]
    weights, raised, wwarn = derive_weights(assessment["profile"])
    results = {u["id"]: evaluate_unit(u, weights, cy, Z) for u in assessment["units"]}

    # Shared trust service: highest category of any dependent, at least II; propagate to a fixed point.
    dependents = {uid: [] for uid in results}
    for u in assessment["units"]:
        for d in u.get("depends_on", []):
            if d in dependents:
                dependents[d].append(u["id"])
    changed, guard = True, 0
    while changed and guard < 50:
        changed, guard = False, guard + 1
        for uid, r in results.items():
            if r.get("excluded") or not r.get("shared_trust") or r.get("gate") == "Application gate":
                continue
            deps = [results[d] for d in dependents[uid] if results[d].get("final_category")]
            if not deps:
                continue
            best = min(d["final_category"] for d in deps)
            if best < r["final_category"]:
                names = ", ".join(d["name"] for d in deps if d["final_category"] == best)
                r["rules"].append(f"Shared trust service: dependent unit(s) {names} are Category {roman(best)}; "
                                  f"category raised from {roman(r['final_category'])}.")
                r["final_category"] = best
                r["qrac"] = True
                changed = True
    for uid, r in results.items():
        r["dependents"] = [results[d]["name"] for d in dependents[uid]]

    scored = [r for r in results.values() if not r.get("excluded")]
    comp = (sum(r["completeness"] for r in scored) / len(scored)) if scored else 0.0
    return dict(results=results, weights=weights, raised=raised, weight_warnings=wwarn, planning_year=Z,
                completeness=comp, provisional=comp < COMPLETENESS_THRESHOLD)


def sort_key(r: dict):
    """Order of work: category, then quick wins first, then score."""
    if r.get("excluded"):
        return (9, 1, 0)
    return (r["final_category"], 0 if r.get("quick_win") else 1, -r.get("qrs", 0))


def clone(x):
    return copy.deepcopy(x)
