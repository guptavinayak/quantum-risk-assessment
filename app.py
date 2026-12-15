"""
Quantum Risk Assessment (QRA-S) - Streamlit app
Implements the Simple Quantum Risk Assessment of the Quantum Risk Assessment Framework
(NITI Aayog & DSCI, December 2026). Run with:  streamlit run app.py
"""
import io
import json
from datetime import date

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from qra import engine as E
from qra.examples import EXAMPLES, demo_bank, example_assessment
from qra.framework import (BAND_LABELS, BANDS, CATEGORIES, CATEGORY_COLOURS, COMPLETENESS_THRESHOLD,
                           CONTRACT_CLAUSES, CONTROL_GAPS, ECOSYSTEM_BODIES, FACTOR_PARAMS, FACTORS, GRADES,
                           PARAM_ORDER, PARAMETERS, PROFILE_ATTRIBUTES, PURPOSES, RECALIBRATION_TRIGGERS, ROLES,
                           SENSITIVITY_PLANNING_YEAR, SHARED_TRUST_KINDS, UNIT_TYPES)

st.set_page_config(page_title="Quantum Risk Assessment (QRA-S)", page_icon="🛡️", layout="wide")

st.markdown("""
<style>
.cat-pill{display:inline-block;padding:2px 10px;border-radius:12px;color:#fff;font-weight:600;font-size:0.9rem}
.small{font-size:0.85rem;color:#555}
div[data-testid="stMetricValue"]{font-size:1.6rem}
</style>""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# State
# ---------------------------------------------------------------------------
def A() -> dict:
    if "A" not in st.session_state:
        st.session_state.A = E.new_assessment()
        st.session_state.A["current_year"] = date.today().year
        st.session_state.nonce = 0
        st.session_state.sel = None
    return st.session_state.A


def k(*parts) -> str:
    return f"v{st.session_state.nonce}_" + "_".join(str(p) for p in parts)


def load(a: dict):
    st.session_state.A = a
    st.session_state.nonce = st.session_state.get("nonce", 0) + 1
    st.session_state.sel = a["units"][0]["id"] if a["units"] else None


def cat_text(c) -> str:
    if not c:
        return "Not scored"
    return f"{E.roman(c)} · {CATEGORIES[c]['name']}"


def pill(c) -> str:
    if not c:
        return '<span class="cat-pill" style="background:#777">Not scored</span>'
    return f'<span class="cat-pill" style="background:{CATEGORY_COLOURS[c]}">Category {cat_text(c)}</span>'


A()

# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## 🛡️ Quantum Risk Assessment")
    st.caption("Simple Assessment (QRA-S) under the Quantum Risk Assessment Framework, NITI Aayog & DSCI, Dec 2026")
    page = st.radio("Go to", ["Overview & method", "1 · Institution profile", "2 · Assessment units",
                              "3 · Results & priority plan", "4 · Registers & reports"], key="page")
    st.divider()
    a = A()
    st.markdown(f"**{a['institution'] or 'Untitled assessment'}**")
    st.caption(f"{len(a['units'])} assessment unit(s) · planning year {a['planning_year']}")

    st.markdown("#### Save / open")
    st.download_button("💾 Save assessment (.json)", data=json.dumps(a, indent=2),
                       file_name=f"qra_assessment_{date.today().isoformat()}.json", mime="application/json",
                       width="stretch")
    up = st.file_uploader("Open a saved assessment", type=["json"], key="uploader")
    if up is not None and st.session_state.get("last_upload") != (up.name, up.size):
        try:
            data = json.loads(up.getvalue().decode("utf-8"))
            base = E.new_assessment()
            base.update({kk: v for kk, v in data.items() if kk in base})
            for u in base["units"]:
                tmpl = E.new_unit()
                for kk, v in tmpl.items():
                    u.setdefault(kk, v)
                for pid in PARAM_ORDER:
                    u["params"].setdefault(pid, E.new_param())
            st.session_state.last_upload = (up.name, up.size)
            load(base)
            st.rerun()
        except Exception as ex:  # noqa: BLE001
            st.error(f"Could not read that file: {ex}")

    st.markdown("#### Examples")
    ex_opts = ["Demo bank portfolio (4.1, 4.6, 4.7, 4.8)"] + [f"{kk} {v['name']}" for kk, v in EXAMPLES.items()]
    ex_choice = st.selectbox("Load a worked example", ex_opts, key="ex_choice")
    c1, c2 = st.columns(2)
    if c1.button("Load", width="stretch"):
        load(demo_bank() if ex_choice.startswith("Demo") else example_assessment(ex_choice.split()[0]))
        st.rerun()
    if c2.button("New blank", width="stretch"):
        na = E.new_assessment()
        na["current_year"] = date.today().year
        load(na)
        st.rerun()
    st.divider()
    st.caption("Independent implementation of the published method for institutions' own use. Not an official "
               "tool of NITI Aayog or DSCI. A low score does not attest to the adequacy of cyber security controls.")


# ---------------------------------------------------------------------------
# Page: Overview & method
# ---------------------------------------------------------------------------
def page_overview():
    st.title("Quantum Risk Assessment — Simple Assessment (QRA-S)")
    st.markdown(
        "This app lets an institution run the **Simple Quantum Risk Assessment (QRA-S)** set out in the "
        "*Quantum Risk Assessment Framework* (NITI Aayog & DSCI, December 2026) across every assessment unit — "
        "applications, shared cryptographic services and network or perimeter transport layers — and produce the "
        "**Quantum Risk Score**, the **Priority Category**, the indicators, gates and override rules, and the "
        "registers the framework asks for.")
    st.markdown("""
**How to use it**
1. **Institution profile** — answer the seven yes/no attributes once. They set the parameter weights by the published rule (para 2.3.5).
2. **Assessment units** — add each application / shared service / transport layer and answer the 18 parameters (REVEAL · CHANGE · DAMAGE). For each, pick the band whose written criteria match the evidence, choose a score within it (nearer the top where the case is less favourable), record the reason and the evidence, and grade the evidence (A, B, C or Unknown). Unanswered parameters stay **Unknown and score 100**.
3. **Results & priority plan** — see the ranked order of work, categories, indicators, rules applied, quick wins and the Z = 2033 sensitivity run.
4. **Registers & reports** — QRA-C candidates, vendor readiness register, ecosystem list, third-party interface register, control gaps, evidence to complete, and Excel / JSON / board-summary downloads.

Save the assessment as a JSON file to keep it as a maintained record and re-open it when you recalibrate.
""")
    st.subheader("Priority Categories (para 2.3.2)")
    st.dataframe(pd.DataFrame([dict(Category=f"{v['roman']}: {v['name']}", Score=v["range"], Meaning=v["meaning"],
                                    **{"Indicative action": v["action"]}) for v in CATEGORIES.values()]),
                 hide_index=True, width="stretch")
    st.caption("Thresholds are provisional and will be calibrated in the pilot assessments.")

    st.subheader("Method of calculation (para 3.5)")
    st.markdown("""
1. Each of the 18 parameters is scored 1–100 within the band whose criteria match the evidence, with an evidence grade.
2. The **application gate** is tested first (E5 ≤ 20: symmetric/hash only or remediated → Category IV).
3. Each factor score is the weighted average of its six parameters using the **profile weights**: `Factor = Σ(weight × score) / 100`.
4. **Quantum Risk Score = Exposure^0.4 × Remediation^0.2 × Severity^0.4**, which sets the Priority Category.
5. Indicators (HNDL, TNFL, Fleet, Ecosystem) are derived; the **boundary rule** and **override rules** are applied; the **timing gate** is tested last (not for units covered by an override); **quick wins** are noted.
""")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Evidence grades (para 2.5)**")
        st.dataframe(pd.DataFrame([dict(Grade=v["name"], Basis=v["basis"], Treatment=v["treatment"])
                                   for v in GRADES.values()]), hide_index=True, width="stretch")
        st.caption("Completeness = share of answers graded A or B. Below 70% the results are presented to the "
                   "board as provisional.")
        st.markdown("**Indicators (para 2.4.2)**")
        st.markdown("""
- **HNDL** — Route and Endurance each ≥ 80, and a confidentiality purpose (P1, P3, P7) is recorded.
- **TNFL** — Enforceability and Endurance each ≥ 80, and a signature or certificate purpose (P4, P6) is recorded.
- **Fleet** — Hardware and key material ≥ 80.
- **Ecosystem** — Control of the fix ≥ 80 because an ecosystem body governs the specification.
""")
    with c2:
        st.markdown("**Override rules (para 2.4.3)** — set a minimum category")
        st.markdown("""
- **Harvest exposure** — HNDL set and Data and customers ≥ 80 → at least **II**
- **Forgery exposure** — TNFL set → at least **II**
- **Field hardware** — Fleet set → at least **II**; reissuance/refresh cycle is the floor of the schedule
- **Shared trust service** — root/issuing CA, HSM estate, identity provider, KMS, or Network of dependents ≥ 80 → highest category of any dependent, at least **II**; QRA-C once issued
- **Market infrastructure core function** — settlement, clearing, depository ledger, order matching or payment switching of an MII / PSO → **I**
""")
        st.markdown("**Gates (para 2.4.1)** — Application gate (E5 ≤ 20) and Timing gate (current year + time to "
                    "remediate + endurance falls before the planning year) place a unit in Category IV.")
        st.markdown("**Boundary rule** — a score within two points below a threshold, with at least one indicator "
                    "set, moves up one category. **Quick win** — Exposure and Severity ≥ 75 and Remediation ≤ 40.")

    st.subheader("Governance (para 2.7)")
    st.dataframe(pd.DataFrame(ROLES, columns=["Role", "Responsibility"]), hide_index=True, width="stretch")
    st.caption("The function responsible for answering a parameter should not review its own assessment. The CISO "
               "or CRO reviews scores, and internal audit provides independent assurance.")
    with st.expander("Recalibration triggers (para 2.5)"):
        for t in RECALIBRATION_TRIGGERS:
            st.markdown(f"- {t}")
    with st.expander("Annexure A — purposes of public-key cryptography"):
        st.dataframe(pd.DataFrame([dict(Code=kk, Purpose=v["name"], Examples=v["examples"], Exposure=v["exposure"],
                                        Band=BAND_LABELS[v["band"]]) for kk, v in PURPOSES.items()]),
                     hide_index=True, width="stretch")
    with st.expander("Annexure B — contract clauses for vendors and partners"):
        st.dataframe(pd.DataFrame(CONTRACT_CLAUSES, columns=["Clause", "Requirement"]), hide_index=True,
                     width="stretch")
    with st.expander("Scope and control gaps (para 1.3)"):
        st.markdown("The framework addresses risk from the compromise of **public-key** cryptography. Weakening of "
                    "symmetric cryptography and hash functions is a matter for review rather than remediation. "
                    "QRA-S measures quantum risk only; the assessor records a control gap and refers it to cyber "
                    "risk management where an application:")
        for kk, v in CONTROL_GAPS.items():
            st.markdown(f"- **({kk})** {v}")
    with st.expander("Interpretations made in this app (please review)", expanded=False):
        for t, d in E.INTERPRETATIONS:
            st.markdown(f"- **{t}.** {d}")


# ---------------------------------------------------------------------------
# Page: Institution profile
# ---------------------------------------------------------------------------
def page_profile():
    a = A()
    st.title("1 · Institution profile and assessment header")
    st.caption("Recorded once at the start (para 2.3.4), approved through existing IT governance (e.g. the IT "
               "Strategy Committee), reported to the board, and reviewed annually or on a change of business.")
    c1, c2 = st.columns(2)
    a["institution"] = c1.text_input("Institution", a["institution"], key=k("inst"))
    a["assessor"] = c2.text_input("Assessment coordinated by (CISO / equivalent)", a["assessor"], key=k("assr"))
    a["assessment_date"] = c1.text_input("Assessment date", a["assessment_date"] or date.today().isoformat(),
                                         key=k("adate"))
    a["approved_by"] = c2.text_input("Profile approved by (e.g. IT Strategy Committee, date)", a["approved_by"],
                                     key=k("appr"))
    c3, c4 = st.columns(2)
    a["current_year"] = int(c3.number_input("Current year", 2020, 2040, int(a["current_year"]), key=k("cy")))
    a["planning_year"] = int(c4.number_input(
        "Planning year Z", 2020, 2040, int(a["planning_year"]), key=k("z"),
        help="Sector default 2029 (Critical Information Infrastructure milestone in Quantum Safe Ecosystem in India). "
             "An institution may adopt an earlier year. Every assessment is also run with Z = 2033."))
    if a["planning_year"] != 2029:
        st.info(f"Planning year set to {a['planning_year']}; the sector default is 2029.")

    st.subheader("Profile attributes (Table 5)")
    for key_, attr in PROFILE_ATTRIBUTES.items():
        raises = ", ".join(f"{p} {PARAMETERS[p]['name']} +{v}" for p, v in attr["raises"].items())
        a["profile"][key_] = st.checkbox(
            f"**{attr['name']}** — {attr['criterion']}", value=bool(a["profile"].get(key_)), key=k("prof", key_),
            help=f"Typical: {attr['typical']}. Raises: {raises}. Basis: {attr['basis']}.")

    weights, raised, warns = E.derive_weights(a["profile"])
    st.subheader("Derived weights (para 2.3.5)")
    st.caption("Points from Table 6 are added to the standard weights, each factor is rescaled to 100 and rounded to "
               "whole numbers; leftover points go to the largest fractional parts, in parameter order on ties.")
    cols = st.columns(3)
    for col, f in zip(cols, "EMS"):
        df = pd.DataFrame([dict(Ref=p, Parameter=PARAMETERS[p]["name"], Standard=PARAMETERS[p]["weight"],
                                Raised=raised[p], Profile=weights[p],
                                Range=f"{PARAMETERS[p]['range'][0]}–{PARAMETERS[p]['range'][1]}")
                           for p in FACTOR_PARAMS[f]])
        col.markdown(f"**{FACTORS[f]['name']} ({FACTORS[f]['acronym']})**")
        col.dataframe(df, hide_index=True, width="stretch")
    for w in warns:
        st.warning(w)


# ---------------------------------------------------------------------------
# Page: Units
# ---------------------------------------------------------------------------
def add_unit():
    u = E.new_unit(f"Assessment unit {len(A()['units']) + 1}")
    A()["units"].append(u)
    st.session_state.sel = u["id"]


def dup_unit():
    a = A()
    src = next((u for u in a["units"] if u["id"] == st.session_state.sel), None)
    if src:
        u = E.clone(src)
        u["id"] = E.new_unit()["id"]
        u["name"] = src["name"] + " (copy)"
        a["units"].append(u)
        st.session_state.sel = u["id"]


def del_unit():
    a = A()
    sel = st.session_state.sel
    a["units"] = [u for u in a["units"] if u["id"] != sel]
    for u in a["units"]:
        u["depends_on"] = [d for d in u.get("depends_on", []) if d != sel]
    st.session_state.sel = a["units"][0]["id"] if a["units"] else None


def band_radio(uid, pid, prm):
    crit = PARAMETERS[pid]["criteria"]
    opts = [4, 3, 2, 1, 0]
    cur = prm.get("band", 4)
    b = st.radio("Band — select the criteria that match the evidence", opts, index=opts.index(cur),
                 format_func=lambda i: f"{BAND_LABELS[i]}: {crit[i]}", key=k(uid, pid, "band"))
    return b


def helper_inputs(uid, pid, prm, a):
    """Render the helper inputs for a parameter and return the derived band (or None)."""
    h = prm.setdefault("h", {})
    if pid == "E2":
        c1, c2 = st.columns([1, 2])
        h["permanent"] = c2.checkbox("Permanent / for as long as the holding or contract exists",
                                     bool(h.get("permanent")), key=k(uid, pid, "perm"))
        y = c1.number_input("Years the data or signatures stay sensitive", 0.0, 100.0,
                            float(h.get("years") if h.get("years") is not None else 0.0), 0.5,
                            key=k(uid, pid, "years"), disabled=h["permanent"])
        h["years"] = None if h["permanent"] else y
        return E.e2_band(h)
    if pid == "E3":
        c1, c2 = st.columns(2)
        h["customer_share"] = c1.number_input("Customer share (% of the institution's customers)", 0.0, 100.0,
                                              float(h.get("customer_share") or 0), key=k(uid, pid, "cs"))
        h["value_share"] = c2.number_input("Value share (% of value processed last financial year)", 0.0, 100.0,
                                           float(h.get("value_share") or 0), key=k(uid, pid, "vs"))
        h["most_concentrated"] = c1.checkbox("The institution's most concentrated store of customer, transaction or "
                                             "ownership data", bool(h.get("most_concentrated")), key=k(uid, pid, "mc"))
        h["high_value_per_record"] = c2.checkbox("High value per record", bool(h.get("high_value_per_record")),
                                                 key=k(uid, pid, "hv"))
        st.caption("The band is set by the higher of the two shares; they are not added or averaged.")
        return E.e3_band(h)
    if pid == "E4":
        c1, c2 = st.columns(2)
        path = h.get("path", E.E4_PATHS[2])
        h["path"] = c1.selectbox("Path assessed under Route", E.E4_PATHS, index=E.E4_PATHS.index(path),
                                 key=k(uid, pid, "path"))
        h["years"] = c2.number_input("Years on this path (current year less the year the path was adopted)", 0, 60,
                                     int(h.get("years") or 0), 1, key=k(uid, pid, "yrs"))
        return E.e4_band(h)
    if pid == "E5":
        h["purposes"] = st.multiselect(
            "Purposes of public-key cryptography (Annexure A) — record every purpose still on classical algorithms",
            list(PURPOSES), default=h.get("purposes") or [], key=k(uid, pid, "purp"),
            format_func=lambda p: f"{p} {PURPOSES[p]['name']} ({BAND_LABELS[PURPOSES[p]['band']]})")
        c1, c2 = st.columns(2)
        h["symmetric_only"] = c1.checkbox("Uses symmetric cryptography and hash functions only",
                                          bool(h.get("symmetric_only")), key=k(uid, pid, "sym"))
        h["all_remediated"] = c2.checkbox("Every purpose uses quantum-resilient algorithms (alone or hybrid), "
                                          "confirmed with Grade A evidence", bool(h.get("all_remediated")),
                                          key=k(uid, pid, "rem"))
        st.caption("The least favourable purpose sets the band. A purpose already on quantum-resilient algorithms "
                   "with Grade A evidence is not recorded.")
        return E.e5_band(h)
    if pid == "E6":
        c1, c2 = st.columns(2)
        h["no_estimate"] = c2.checkbox("No completion date can be estimated", bool(h.get("no_estimate")),
                                       key=k(uid, pid, "noest"))
        m = c1.number_input("Estimated elapsed time to remediate (months)", 0, 240,
                            int(h.get("months") if h.get("months") is not None else 0), key=k(uid, pid, "months"),
                            disabled=h["no_estimate"],
                            help="Estimated by the owner from the constraints recorded under Governance of change.")
        h["months"] = m
        if not h["no_estimate"]:
            cy = E.completion_year(a["current_year"], m)
            st.caption(f"Expected completion year **{cy}** vs planning year **{a['planning_year']}** "
                       f"(margin {a['planning_year'] - cy:+d} years).")
        return E.e6_band(h, a["current_year"], a["planning_year"])
    if pid == "M1":
        c1, c2, c3 = st.columns([1.2, 1, 1.4])
        h["ecosystem"] = c1.checkbox("Remediation depends on an ecosystem body", bool(h.get("ecosystem")),
                                     key=k(uid, pid, "eco"),
                                     help="NPCI, a card scheme, SWIFT, an exchange, a depository, UIDAI, CCA...")
        if h["ecosystem"]:
            body = h.get("body", ECOSYSTEM_BODIES[0])
            h["body"] = c2.selectbox("Body", ECOSYSTEM_BODIES, index=ECOSYSTEM_BODIES.index(body)
                                     if body in ECOSYSTEM_BODIES else 0, key=k(uid, pid, "body"))
            h["spec_ref"] = c3.text_input("Specification reference", h.get("spec_ref", ""), key=k(uid, pid, "spec"))
        h["owner_ref"] = st.text_input("Ownership statement (in-house / vendor and contract ref / ecosystem body)",
                                       h.get("owner_ref", ""), key=k(uid, pid, "own"))
        return None
    if pid == "M5":
        c1, c2 = st.columns(2)
        h["integrations"] = c1.number_input("Number of integrations", 0, 5000, int(h.get("integrations") or 0),
                                            key=k(uid, pid, "int"))
        win = h.get("window", E.M5_WINDOWS[0])
        h["window"] = c2.selectbox("Change windows", E.M5_WINDOWS, index=E.M5_WINDOWS.index(win),
                                   key=k(uid, pid, "win"))
        apv = h.get("approval", E.M5_APPROVALS[0])
        h["approval"] = c1.selectbox("Approvals / certification", E.M5_APPROVALS, index=E.M5_APPROVALS.index(apv),
                                     key=k(uid, pid, "apv"))
        h["core_platform"] = c2.checkbox("Core or mainframe platform", bool(h.get("core_platform")),
                                         key=k(uid, pid, "core"))
        h["rollback"] = c2.checkbox("Tested rollback available", bool(h.get("rollback")), key=k(uid, pid, "rb"))
        st.caption("Where integrations, windows and approvals point to different bands, the higher band applies.")
        return E.m5_band(h)
    if pid == "M6":
        c1, c2 = st.columns(2)
        h["in_house"] = c1.checkbox("Developed in-house (no vendor or partner involved)", bool(h.get("in_house")),
                                    key=k(uid, pid, "inh"))
        if not h["in_house"]:
            stages = ["0 · No statement", "1 · Statement of intent without dates",
                      "2 · Published roadmap with a date for the product",
                      "3 · Quantum-resilient or hybrid support in a current release",
                      "4 · Quantum-resilient cryptography enabled by default in the version in use"]
            h["stage"] = c1.selectbox("Vendor readiness stage (as stated)", list(range(5)),
                                      index=int(h.get("stage", 0)), format_func=lambda i: stages[i],
                                      key=k(uid, pid, "stage"))
            vopt = E.M6_VERIFY
            h["verification"] = c2.selectbox("Can the institution verify it? (para 2.6)", vopt,
                                             index=vopt.index(h.get("verification", vopt[2])),
                                             key=k(uid, pid, "ver"),
                                             help="CBOM; algorithms observed on the interface; key custody and "
                                                  "revocation; test results in own environment; compromise "
                                                  "notification clause.")
            h["end_of_life"] = c1.checkbox("Product at end of life", bool(h.get("end_of_life")),
                                           key=k(uid, pid, "eol"))
            h["leverage"] = c2.checkbox("Contractual leverage over the date", bool(h.get("leverage")),
                                        key=k(uid, pid, "lev"))
            h["date_within_lead_time"] = c1.checkbox("Vendor date falls within the lead time",
                                                     bool(h.get("date_within_lead_time")), key=k(uid, pid, "dlt"))
            h["sensitive_exchange"] = c2.checkbox("Exchanges payment instructions, customer data or credentials "
                                                  "with the counterparty", bool(h.get("sensitive_exchange")),
                                                  key=k(uid, pid, "sx"))
        return E.m6_band(h)
    if pid == "S2":
        c1, c2 = st.columns(2)
        h["mii_settlement"] = c1.checkbox("MII / payment system operator application carrying settlement, clearing "
                                          "or switching instructions", bool(h.get("mii_settlement")),
                                          key=k(uid, pid, "mii"))
        h["no_funds"] = c2.checkbox("No movement of funds", bool(h.get("no_funds")), key=k(uid, pid, "nof"))
        h["weekly_loss"] = c1.number_input("One-week forgery loss (₹ crore)", 0.0, 1e9,
                                           float(h.get("weekly_loss") or 0), key=k(uid, pid, "wl"),
                                           help="After limits and fraud controls not dependent on this cryptography; "
                                                "excluding amounts recoverable within one year.")
        h["net_worth"] = c2.number_input("Net worth, latest audited balance sheet (₹ crore)", 0.0, 1e9,
                                         float(h.get("net_worth") or 0), key=k(uid, pid, "nw"))
        if h.get("net_worth"):
            st.caption(f"One-week forgery loss = {float(h['weekly_loss']) / float(h['net_worth']) * 100:.3f}% of "
                       f"net worth.")
        return E.s2_band(h)
    return None


def render_param(unit, pid, weights, a):
    uid = unit["id"]
    prm = unit["params"][pid]
    meta = PARAMETERS[pid]
    with st.expander(f"**{pid} · {meta['name']}**  —  profile weight {weights[pid]}%", expanded=False):
        st.markdown(f"<div class='small'>{meta['definition']}</div>", unsafe_allow_html=True)
        st.markdown(f"<div class='small'><b>Evidence to be recorded:</b> {meta['evidence']}<br>"
                    f"<b>Usual source (Annexure C):</b> {meta['sources']}</div>", unsafe_allow_html=True)
        st.write("")
        derived = None
        if pid in E.ALWAYS_DERIVED or pid in ("M1",):
            derived = helper_inputs(uid, pid, prm, a)
        elif pid in E.OPTIONAL_HELPERS:
            prm["helper"] = st.toggle("Use the helper to set the band from facts", bool(prm.get("helper")),
                                      key=k(uid, pid, "helper"))
            if prm["helper"]:
                derived = helper_inputs(uid, pid, prm, a)

        if pid in E.ALWAYS_DERIVED or (pid in E.OPTIONAL_HELPERS and prm.get("helper")):
            b = derived
            if b is None:
                st.warning("Not enough information to set the band yet — scored as Unknown (100).")
            else:
                st.success(f"Band **{BAND_LABELS[b]}**: {meta['criteria'][b]}")
        else:
            b = band_radio(uid, pid, prm)
        if pid == "S3" and unit.get("mii_core"):
            st.caption("Market infrastructure institutions are assigned level 100 by definition.")

        c1, c2 = st.columns([2, 3])
        if b is not None:
            lo, hi = BANDS[b]
            cur = prm.get("score")
            default = int(cur) if cur is not None and lo <= cur <= hi else E.band_mid(b)
            s = c1.slider("Score within the band (nearer the top where the case is less favourable)", lo, hi,
                          default, key=k(uid, pid, "score", b))
            prm["band"], prm["score"] = b, s
        grade_opts = ["A", "B", "C", "U"]
        g = c2.radio("Evidence grade", grade_opts, index=grade_opts.index(prm.get("grade", "U")), horizontal=True,
                     format_func=lambda x: GRADES[x]["name"], key=k(uid, pid, "grade"))
        prm["grade"] = g
        c2.caption(GRADES[g]["treatment"])
        eff = 100 if b is None else E.effective(prm["score"], g)
        c1.markdown(f"Recorded score **{'—' if b is None else prm['score']}** → score used **{eff}**")
        prm["reason"] = st.text_area("Reason for the band and score", prm.get("reason", ""), height=68,
                                     key=k(uid, pid, "reason"))
        prm["evidence"] = st.text_area("Evidence (documents, exports, references)", prm.get("evidence", ""),
                                       height=68, key=k(uid, pid, "evid"))


def render_record(r):
    rows = []
    for pid in PARAM_ORDER:
        p = r["params"][pid]
        rows.append({"Ref": pid, "Parameter": PARAMETERS[pid]["name"],
                     "Band": BAND_LABELS[p["band"]] if p["band"] is not None else "—",
                     "Score": p["score"], "Grade": GRADES[p["grade"]]["name"].split(":")[0],
                     "Score used": p["effective"], "Standard weight": PARAMETERS[pid]["weight"],
                     "Profile weight": p["weight"], "Contribution": E.round1(p["contribution"]),
                     "Reason": p["reason"] or p["note"]})
    return pd.DataFrame(rows)


def page_units():
    a = A()
    st.title("2 · Assessment units")
    weights, _, _ = E.derive_weights(a["profile"])

    c1, c2, c3, c4 = st.columns([3, 1, 1, 1])
    ids = [u["id"] for u in a["units"]]
    if st.session_state.get("sel") not in ids:
        st.session_state.sel = ids[0] if ids else None
    names = {u["id"]: u["name"] for u in a["units"]}
    if ids:
        st.session_state.sel = c1.selectbox("Unit", ids, index=ids.index(st.session_state.sel),
                                            format_func=lambda i: names[i], key=k("unitsel", len(ids),
                                                                                  st.session_state.sel))
    c2.button("➕ Add unit", on_click=add_unit, width="stretch")
    c3.button("⧉ Duplicate", on_click=dup_unit, disabled=not ids, width="stretch")
    c4.button("🗑 Delete", on_click=del_unit, disabled=not ids, width="stretch")
    if not ids:
        st.info("Add an assessment unit, or load a worked example from the sidebar to see how it works.")
        return

    unit = next(u for u in a["units"] if u["id"] == st.session_state.sel)
    uid = unit["id"]
    top = st.container()

    tabs = st.tabs(["Details", "Exposure (REVEAL)", "Remediation (CHANGE)", "Severity (DAMAGE)",
                    "Assessment record"])
    with tabs[0]:
        c1, c2 = st.columns(2)
        unit["name"] = c1.text_input("Name", unit["name"], key=k(uid, "name"))
        unit["unit_type"] = c2.selectbox("Assessment unit type", UNIT_TYPES, index=UNIT_TYPES.index(
            unit.get("unit_type", UNIT_TYPES[0])), key=k(uid, "type"))
        unit["description"] = st.text_area("Description (what it does, who uses it, where it runs)",
                                           unit["description"], key=k(uid, "desc"))
        c1, c2 = st.columns(2)
        unit["shared_trust_kind"] = c1.selectbox(
            "Shared trust service", SHARED_TRUST_KINDS,
            index=SHARED_TRUST_KINDS.index(unit.get("shared_trust_kind", SHARED_TRUST_KINDS[0])),
            key=k(uid, "stk"), help="A shared trust service also includes any unit with Network of dependents ≥ 80.")
        others = [u for u in a["units"] if u["id"] != uid]
        unit["depends_on"] = c2.multiselect(
            "Depends on (shared services this unit relies on for identity, keys, certificates or trust)",
            [u["id"] for u in others], default=[d for d in unit.get("depends_on", []) if d in names],
            format_func=lambda i: names.get(i, i), key=k(uid, "deps"))
        c1, c2, c3 = st.columns(3)
        unit["field_hardware"] = c1.checkbox("Field hardware estate (cards, ATMs, terminals, appliances)",
                                             unit.get("field_hardware", False), key=k(uid, "fh"))
        unit["mii_core"] = c2.checkbox("Market infrastructure core function (settlement, clearing, depository "
                                       "ledger, order matching or payment switching of an MII / PSO)",
                                       unit.get("mii_core", False), key=k(uid, "mii"))
        unit["regulator_designated"] = c3.checkbox("Designated by a regulator for QRA-C",
                                                   unit.get("regulator_designated", False), key=k(uid, "reg"))
        if unit["field_hardware"]:
            unit["reissuance_floor"] = st.text_input("Reissuance or refresh cycle (floor of the remediation "
                                                     "schedule)", unit.get("reissuance_floor", ""), key=k(uid, "rf"))
        st.markdown("**Owners and review** (para 2.7)")
        c1, c2, c3 = st.columns(3)
        unit["application_owner"] = c1.text_input("Application owner", unit["application_owner"], key=k(uid, "ao"))
        unit["business_owner"] = c2.text_input("Business / process owner", unit["business_owner"], key=k(uid, "bo"))
        unit["vendor_owner"] = c3.text_input("Vendor owner", unit["vendor_owner"], key=k(uid, "vo"))
        unit["answered_by"] = c1.text_input("Answered by (function)", unit["answered_by"], key=k(uid, "ab"))
        unit["reviewed_by"] = c2.text_input("Reviewed by (CISO / CRO)", unit["reviewed_by"], key=k(uid, "rb"))
        unit["review_date"] = c3.text_input("Review date", unit["review_date"], key=k(uid, "rd"))
        if unit["answered_by"] and unit["answered_by"].strip().lower() == unit["reviewed_by"].strip().lower():
            st.warning("The function answering a parameter should not review its own assessment.")
        st.markdown("**Control gaps** (para 1.3) — recorded and referred to cyber risk management")
        for g, text in CONTROL_GAPS.items():
            unit["control_gaps"][g] = st.checkbox(f"({g}) {text}", unit["control_gaps"].get(g, False),
                                                  key=k(uid, "gap", g))
        if any(unit["control_gaps"].values()):
            unit["control_gap_notes"] = st.text_area("Control gap notes / referral reference",
                                                     unit.get("control_gap_notes", ""), key=k(uid, "gapn"))
        unit["notes"] = st.text_area("Other notes", unit.get("notes", ""), key=k(uid, "notes"))

    for tab, f in zip(tabs[1:4], "EMS"):
        with tab:
            st.caption(f"**{FACTORS[f]['question']}** — open each parameter, choose the band, score, grade and "
                       f"record the reason and evidence.")
            for pid in FACTOR_PARAMS[f]:
                render_param(unit, pid, weights, a)

    # Evaluate after all inputs have been captured
    port = E.evaluate_portfolio(a)
    r = port["results"][uid]
    with tabs[4]:
        if r.get("excluded"):
            st.warning(r["status"])
        else:
            st.dataframe(render_record(r), hide_index=True, width="stretch")
            for x in r["rules"]:
                st.markdown(f"- {x}")
            for x in r["notes"]:
                st.markdown(f"- _{x}_")
    with top:
        if r.get("excluded"):
            st.warning(r["status"])
        else:
            m = st.columns(6)
            m[0].metric("Exposure", f"{r['factors_1dp']['E']:.1f}")
            m[1].metric("Remediation", f"{r['factors_1dp']['M']:.1f}")
            m[2].metric("Severity", f"{r['factors_1dp']['S']:.1f}")
            m[3].metric("Quantum Risk Score", f"{r['qrs_1dp']:.1f}")
            m[4].metric("Completeness", f"{r['completeness'] * 100:.0f}%")
            m[5].markdown(pill(r["final_category"]), unsafe_allow_html=True)
            extra = []
            if r["indicators"]:
                extra.append("Indicators: " + ", ".join(r["indicators"]))
            if r.get("gate"):
                extra.append(r["gate"])
            if r.get("quick_win"):
                extra.append("Quick win")
            if r["overrides"]:
                extra.append("Overrides: " + ", ".join(r["overrides"]))
            if extra:
                m[5].caption(" · ".join(extra))
            unknown = sum(1 for p in PARAM_ORDER if r["params"][p]["grade"] == "U" or r["params"][p]["band"] is None)
            if unknown:
                st.caption(f"{unknown} of 18 parameters are Unknown and scored 100 until evidence is supplied.")
        st.divider()


# ---------------------------------------------------------------------------
# Results
# ---------------------------------------------------------------------------
def register_df(port, units):
    rows = []
    ordered = sorted(port["results"].values(), key=E.sort_key)
    unit_by_id = {u["id"]: u for u in units}
    for i, r in enumerate(ordered, 1):
        u = unit_by_id[r["id"]]
        if r.get("excluded"):
            rows.append({"Order": i, "Unit": r["name"], "Type": u["unit_type"], "Final category": "Not scored",
                         "Rules applied": r["status"]})
            continue
        rules = []
        if r.get("gate"):
            rules.append(r["gate"])
        if r.get("boundary_raised"):
            rules.append("Boundary rule")
        elif r.get("boundary_flag"):
            rules.append("Boundary flag")
        rules += [f"{o} override" for o in r["overrides"]]
        if any("Shared trust service: dependent" in x for x in r["rules"]):
            rules.append("Raised to dependents' category")
        rows.append({
            "Order": i, "Unit": r["name"], "Type": u["unit_type"],
            "Exposure": r["factors_1dp"]["E"], "Remediation": r["factors_1dp"]["M"],
            "Severity": r["factors_1dp"]["S"], "Quantum Risk Score": r["qrs_1dp"],
            "Score category": E.roman(r["score_category"]), "Final category": E.roman(r["final_category"]),
            "Indicators": ", ".join(r["indicators"]) or "None", "Rules applied": "; ".join(rules) or "—",
            "Quick win": "Yes" if r.get("quick_win") else "",
            "Completeness %": round(r["completeness"] * 100),
            "QRA-C": "Yes" if r.get("qrac") else "",
            "Latest start year": str(r["latest_start"]) if r.get("gate") == "Timing gate" else "",
        })
    return pd.DataFrame(rows)


def chart(port):
    rs = [r for r in port["results"].values() if not r.get("excluded")]
    fig = go.Figure()
    for lo, hi, c in ((1, 20, 4), (20, 45, 3), (45, 78, 2), (78, 100, 1)):
        fig.add_vrect(x0=lo, x1=hi, fillcolor=CATEGORY_COLOURS[c], opacity=0.12, line_width=0,
                      annotation_text=f"Category {E.roman(c)}", annotation_position="top left")
    rs = sorted(rs, key=lambda r: r["qrs"])
    fig.add_trace(go.Scatter(
        x=[r["qrs_1dp"] for r in rs], y=list(range(1, len(rs) + 1)), mode="markers+text",
        text=[r["name"] for r in rs], textposition="middle right",
        marker=dict(size=14, color=[CATEGORY_COLOURS[r["final_category"]] for r in rs],
                    symbol=["star" if r.get("quick_win") else "circle" for r in rs],
                    line=dict(width=1, color="#333")),
        hovertext=[f"{r['name']}<br>QRS {r['qrs_1dp']:.1f} · final Category {E.roman(r['final_category'])}"
                   f"<br>E {r['factors_1dp']['E']:.1f} · M {r['factors_1dp']['M']:.1f} · S {r['factors_1dp']['S']:.1f}"
                   for r in rs], hoverinfo="text"))
    fig.update_layout(height=120 + 45 * max(1, len(rs)), xaxis=dict(range=[0, 100], title="Quantum Risk Score"),
                      yaxis=dict(visible=False, range=[0, len(rs) + 1]), margin=dict(l=10, r=10, t=30, b=40),
                      showlegend=False)
    return fig


def sensitivity(a):
    base = E.evaluate_portfolio(a)
    alt = E.evaluate_portfolio(a, SENSITIVITY_PLANNING_YEAR)
    rows = []
    for uid, r in base["results"].items():
        r2 = alt["results"][uid]
        if r.get("excluded"):
            continue
        rows.append({"Unit": r["name"], f"Category (Z={a['planning_year']})": E.roman(r["final_category"]),
                     f"QRS (Z={a['planning_year']})": r["qrs_1dp"],
                     f"Category (Z={SENSITIVITY_PLANNING_YEAR})": E.roman(r2["final_category"]),
                     f"QRS (Z={SENSITIVITY_PLANNING_YEAR})": r2["qrs_1dp"],
                     "Changes category": "Yes" if r["final_category"] != r2["final_category"] else ""})
    return pd.DataFrame(rows)


def page_results():
    a = A()
    st.title("3 · Results & priority plan")
    if not a["units"]:
        st.info("No assessment units yet.")
        return
    port = E.evaluate_portfolio(a)
    st.caption(f"{a['institution'] or 'Untitled'} · current year {a['current_year']} · planning year "
               f"{a['planning_year']} · profile: "
               + (", ".join(PROFILE_ATTRIBUTES[x]["name"] for x, v in a["profile"].items() if v) or "none"))
    if port["provisional"]:
        st.warning(f"Completeness is {port['completeness'] * 100:.0f}% (share of answers graded A or B). Below "
                   f"{COMPLETENESS_THRESHOLD * 100:.0f}% the assessment is presented to the board as **provisional**.")
    for w in port["weight_warnings"]:
        st.warning(w)

    scored = [r for r in port["results"].values() if not r.get("excluded")]
    cols = st.columns(5)
    for i, c in enumerate((1, 2, 3, 4)):
        n = sum(1 for r in scored if r["final_category"] == c)
        cols[i].markdown(f"<div style='border-left:6px solid {CATEGORY_COLOURS[c]};padding-left:10px'>"
                         f"<div class='small'>Category {cat_text(c)}</div>"
                         f"<div style='font-size:2rem;font-weight:600'>{n}</div></div>", unsafe_allow_html=True)
    cols[4].metric("Completeness", f"{port['completeness'] * 100:.0f}%")

    if scored:
        st.plotly_chart(chart(port), width="stretch")
        st.caption("Colour = final category after gates, boundary and override rules. ★ = quick win.")

    st.subheader("Priority register — order of work")
    st.caption("Ordered by final category, quick wins first within a category, then by Quantum Risk Score.")
    st.dataframe(register_df(port, a["units"]), hide_index=True, width="stretch")

    st.subheader(f"Planning-year sensitivity: Z = {a['planning_year']} vs Z = {SENSITIVITY_PLANNING_YEAR}")
    sdf = sensitivity(a)
    changed = sdf[sdf["Changes category"] == "Yes"] if not sdf.empty else sdf
    if changed.empty:
        st.success("No unit changes category when the planning year is set to 2033.")
    else:
        st.warning(f"{len(changed)} unit(s) change category with Z = 2033 — report these to the board (para 2.3.3).")
    st.dataframe(sdf, hide_index=True, width="stretch")

    st.subheader("Assessment record by unit")
    names = {r["id"]: r["name"] for r in port["results"].values()}
    uid = st.selectbox("Unit", list(names), format_func=lambda i: names[i], key=k("res_unit"))
    r = port["results"][uid]
    if r.get("excluded"):
        st.warning(r["status"])
    else:
        st.markdown(pill(r["final_category"]) + f" &nbsp; QRS **{r['qrs_1dp']:.1f}** = "
                    f"{r['factors_1dp']['E']:.1f}^0.4 × {r['factors_1dp']['M']:.1f}^0.2 × {r['factors_1dp']['S']:.1f}^0.4",
                    unsafe_allow_html=True)
        st.dataframe(render_record(r), hide_index=True, width="stretch")
        st.markdown("**Rules applied**")
        for x in r["rules"] or ["No gate, boundary or override rule applies."]:
            st.markdown(f"- {x}")
        for x in r["notes"]:
            st.markdown(f"- _{x}_")
        if r.get("dependents"):
            st.caption("Units that depend on this one: " + ", ".join(r["dependents"]))
        st.caption(f"Indicative action: {CATEGORIES[r['final_category']]['action']}")


# ---------------------------------------------------------------------------
# Registers & reports
# ---------------------------------------------------------------------------
def registers(a, port):
    units = {u["id"]: u for u in a["units"]}
    R = port["results"]
    qrac, vendor, eco, iface, gaps, evid = [], [], [], [], [], []
    for uid, u in units.items():
        r = R[uid]
        if any(u["control_gaps"].values()):
            gaps.append({"Unit": u["name"], **{f"Gap ({g})": "Yes" if u["control_gaps"][g] else ""
                                               for g in CONTROL_GAPS}, "Notes": u.get("control_gap_notes", "")})
        if r.get("excluded"):
            continue
        if r.get("qrac"):
            why = []
            if r["final_category"] in (1, 2):
                why.append(f"Category {E.roman(r['final_category'])}")
            if r.get("shared_trust"):
                why.append("Shared trust service")
            if u.get("mii_core"):
                why.append("MII core function")
            if u.get("regulator_designated"):
                why.append("Regulator-designated")
            qrac.append({"Unit": u["name"], "Final category": E.roman(r["final_category"]),
                         "QRS": r["qrs_1dp"], "Reason for QRA-C": ", ".join(why)})
        h6 = u["params"]["M6"].get("h") or {}
        if not h6.get("in_house"):
            vendor.append({"Unit": u["name"], "Vendor / counterparty": u.get("vendor_owner", ""),
                           "Stated stage": h6.get("stage", ""), "Verification": h6.get("verification", ""),
                           "Effective stage": (1 if h6.get("verification") == E.M6_VERIFY[2] and h6.get("stage", 0)
                                               else h6.get("stage", "")),
                           "Leverage": "Yes" if h6.get("leverage") else "", "End of life": "Yes" if h6.get(
                               "end_of_life") else "",
                           "M6 score used": r["params"]["M6"]["effective"]})
            if h6.get("sensitive_exchange"):
                iface.append({"Unit": u["name"], "Counterparty": u.get("vendor_owner", ""),
                              "Exchanges": "Payment instructions, customer data or credentials",
                              "Verification (para 2.6)": h6.get("verification", ""),
                              "M6 score used": r["params"]["M6"]["effective"]})
        h1 = u["params"]["M1"].get("h") or {}
        if h1.get("ecosystem"):
            eco.append({"Unit": u["name"], "Ecosystem body": h1.get("body", ""),
                        "Specification": h1.get("spec_ref", ""), "M1 score used": r["params"]["M1"]["effective"],
                        "Ecosystem indicator": "Yes" if "Ecosystem" in r["indicators"] else ""})
        for pid in PARAM_ORDER:
            p = r["params"][pid]
            if p["grade"] in ("C", "U") or p["band"] is None:
                evid.append({"Unit": u["name"], "Ref": pid, "Parameter": PARAMETERS[pid]["name"],
                             "Grade": GRADES[p["grade"]]["name"], "Score used": p["effective"],
                             "Evidence needed": PARAMETERS[pid]["evidence"]})
    return dict(qrac=pd.DataFrame(qrac), vendor=pd.DataFrame(vendor), eco=pd.DataFrame(eco),
                iface=pd.DataFrame(iface), gaps=pd.DataFrame(gaps), evid=pd.DataFrame(evid))


def records_long(a, port):
    rows = []
    for u in a["units"]:
        r = port["results"][u["id"]]
        if r.get("excluded"):
            continue
        df = render_record(r)
        df.insert(0, "Unit", u["name"])
        df["Evidence"] = [r["params"][p]["evidence"] for p in PARAM_ORDER]
        rows.append(df)
    return pd.concat(rows) if rows else pd.DataFrame()


def board_summary(a, port, regs, sdf) -> str:
    R = sorted(port["results"].values(), key=E.sort_key)
    scored = [r for r in R if not r.get("excluded")]
    prof = ", ".join(PROFILE_ATTRIBUTES[x]["name"] for x, v in a["profile"].items() if v) or "none"
    lines = [f"# Quantum Risk Assessment (QRA-S) — board summary",
             f"**Institution:** {a['institution'] or '—'}  ",
             f"**Assessment date:** {a['assessment_date'] or date.today().isoformat()}  ",
             f"**Coordinated by:** {a['assessor'] or '—'} · **Profile approved by:** {a['approved_by'] or '—'}  ",
             f"**Institution profile:** {prof}  ",
             f"**Planning year (Z):** {a['planning_year']} (also run at Z = {SENSITIVITY_PLANNING_YEAR})  ",
             f"**Method:** Quantum Risk Assessment Framework, NITI Aayog & DSCI (Dec 2026), Simple Assessment.", "",
             f"**Completeness:** {port['completeness'] * 100:.0f}% of answers graded A or B"
             + (" — **PROVISIONAL** (below 70%)." if port["provisional"] else "."), "",
             "## Priority categories", "| Category | Units |", "|---|---|"]
    for c in (1, 2, 3, 4):
        lines.append(f"| {cat_text(c)} | {sum(1 for r in scored if r['final_category'] == c)} |")
    lines += ["", "## Order of work (Categories I and II)", "| # | Unit | QRS | Category | Indicators | Rules |",
              "|---|---|---|---|---|---|"]
    n = 0
    for r in scored:
        if r["final_category"] in (1, 2):
            n += 1
            rules = [r["gate"]] if r.get("gate") else []
            rules += (["Boundary rule"] if r.get("boundary_raised") else []) + r["overrides"]
            if r.get("quick_win"):
                rules.append("Quick win")
            lines.append(f"| {n} | {r['name']} | {r['qrs_1dp']:.1f} | {E.roman(r['final_category'])} | "
                         f"{', '.join(r['indicators']) or '—'} | {', '.join(rules) or '—'} |")
    if n == 0:
        lines.append("| — | None | | | | |")
    qw = [r["name"] for r in scored if r.get("quick_win")]
    if qw:
        lines += ["", "**Quick wins** (may be remediated first): " + "; ".join(qw)]
    tg = [r for r in scored if r.get("gate") == "Timing gate"]
    if tg:
        lines += ["", "## Category IV by timing gate — latest year to begin remediation"]
        lines += [f"- {r['name']}: begin by {r['latest_start']}" for r in tg]
    if not sdf.empty:
        ch = sdf[sdf["Changes category"] == "Yes"]
        lines += ["", f"## Units that change category with Z = {SENSITIVITY_PLANNING_YEAR}"]
        lines += ([f"- {row['Unit']}: {row.iloc[1]} → {row.iloc[3]}" for _, row in ch.iterrows()]
                  or ["- None"])
    lines += ["", f"## QRA-C candidates: {len(regs['qrac'])}",
              f"## Ecosystem dependencies: {len(regs['eco'])}",
              f"## Third-party interfaces exchanging sensitive data: {len(regs['iface'])}",
              f"## Control gaps referred to cyber risk management: {len(regs['gaps'])}",
              f"## Parameters still Grade C or Unknown: {len(regs['evid'])}", "",
              "_A low Quantum Risk Score does not attest to the adequacy of an application's cyber security "
              "controls. Thresholds are provisional pending pilot calibration._"]
    return "\n".join(lines)


def page_registers():
    a = A()
    st.title("4 · Registers & reports")
    if not a["units"]:
        st.info("No assessment units yet.")
        return
    port = E.evaluate_portfolio(a)
    regs = registers(a, port)
    sdf = sensitivity(a)
    labels = [("qrac", "QRA-C candidates", "Categories I and II, shared trust services, MII core functions and "
                                           "regulator-designated systems (para 2.2)."),
              ("vendor", "Vendor readiness register", "From External readiness (M6). An unverifiable stage is "
                                                      "treated as stage 1 (para 2.6). Vendor taken from the unit's "
                                                      "'Vendor owner' field."),
              ("eco", "Ecosystem list", "Units whose remediation depends on an ecosystem body (M1)."),
              ("iface", "Third-party interface register", "Interfaces exchanging payment instructions, customer "
                                                          "data or credentials (M6)."),
              ("gaps", "Control gaps", "Recorded under para 1.3 and referred to cyber risk management."),
              ("evid", "Evidence to complete", "Parameters graded C (scored +20) or Unknown (scored 100).")]
    tabs = st.tabs([l[1] for l in labels] + ["Downloads"])
    for tab, (key_, title, cap) in zip(tabs, labels):
        with tab:
            st.caption(cap)
            if regs[key_].empty:
                st.info("Nothing to show.")
            else:
                st.dataframe(regs[key_], hide_index=True, width="stretch")
    with tabs[-1]:
        reg = register_df(port, a["units"])
        weights, raised, _ = E.derive_weights(a["profile"])
        wdf = pd.DataFrame([dict(Ref=p, Parameter=PARAMETERS[p]["name"], Standard=PARAMETERS[p]["weight"],
                                 Raised=raised[p], Profile=weights[p]) for p in PARAM_ORDER])
        hdr = pd.DataFrame([("Institution", a["institution"]), ("Assessment date", a["assessment_date"]),
                            ("Coordinated by", a["assessor"]), ("Profile approved by", a["approved_by"]),
                            ("Current year", a["current_year"]), ("Planning year", a["planning_year"]),
                            ("Completeness", f"{port['completeness'] * 100:.0f}%"),
                            ("Provisional", "Yes" if port["provisional"] else "No")]
                           + [(PROFILE_ATTRIBUTES[x]["name"], "Yes" if v else "No") for x, v in a["profile"].items()],
                           columns=["Item", "Value"])
        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as xw:
            hdr.to_excel(xw, sheet_name="Header & profile", index=False)
            reg.to_excel(xw, sheet_name="Priority register", index=False)
            records_long(a, port).to_excel(xw, sheet_name="Assessment records", index=False)
            wdf.to_excel(xw, sheet_name="Weights", index=False)
            sdf.to_excel(xw, sheet_name="Z sensitivity", index=False)
            for key_, title, _ in labels:
                regs[key_].to_excel(xw, sheet_name=title[:31], index=False)
            pd.DataFrame(E.INTERPRETATIONS, columns=["Topic", "Interpretation"]).to_excel(
                xw, sheet_name="Interpretations", index=False)
        stamp = date.today().isoformat()
        st.download_button("📊 Excel workbook (register, records, registers)", buf.getvalue(),
                           file_name=f"qra_results_{stamp}.xlsx", width="stretch",
                           mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        md = board_summary(a, port, regs, sdf)
        st.download_button("📝 Board summary (Markdown)", md, file_name=f"qra_board_summary_{stamp}.md",
                           width="stretch")
        st.download_button("📄 Priority register (CSV)", reg.to_csv(index=False), file_name=f"qra_register_{stamp}.csv",
                           width="stretch")
        st.download_button("💾 Full assessment (JSON, re-openable)", json.dumps(a, indent=2),
                           file_name=f"qra_assessment_{stamp}.json", width="stretch")
        with st.expander("Preview board summary"):
            st.markdown(md)


{"Overview & method": page_overview, "1 · Institution profile": page_profile, "2 · Assessment units": page_units,
 "3 · Results & priority plan": page_results, "4 · Registers & reports": page_registers}[page]()
