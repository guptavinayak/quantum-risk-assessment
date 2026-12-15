# Quantum Risk Assessment (QRA-S) app

A Streamlit app for running the **Simple Quantum Risk Assessment (QRA-S)** of the
*Quantum Risk Assessment Framework* (NITI Aayog & DSCI, December 2026) across an institution's estate.
It follows the December 2026 text, including the redrawn Existing exposure bands (Table 16) and the revised worked examples 4.3 and 4.4.

It is an independent implementation of the published method, not an official tool of NITI Aayog or DSCI.

## Run it

Requires Python 3.10 or later.

```bash
cd quantum_risk_app
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

The app opens at http://localhost:8501. To check the scoring engine against the framework's worked examples:

```bash
pip install pytest
python -m pytest -q tests
```

## Hosted on Streamlit Community Cloud

The app runs on Streamlit Community Cloud straight from this GitHub repository, so it stays up with your PC off,
and every push to `main` redeploys it. GitHub Actions runs the tests on each push (Actions tab, "Tests").

To set it up once: go to https://share.streamlit.io, sign in with GitHub, choose **Create app**, then pick this
repository, branch `main` and file `app.py`, and choose **Deploy**. For a private repository, open the app's
**Share** settings to choose who can open it.

## What it does

| Framework element | Where in the app |
|---|---|
| Assessment header and institution profile: 7 attributes (2.3.4) | **1 · Institution profile** |
| Profile adjustment rule: Table 6, rescaling and largest-remainder rounding (2.3.5) | Weights are derived automatically and shown |
| Planning year Z (default 2029) and current year (2.3.3) | **1 · Institution profile** |
| Assessment units: applications, shared cryptographic services, transport layers (2.2) | **2 · Assessment units** |
| 18 parameters, REVEAL · CHANGE · DAMAGE, with five written bands each (Ch. 3) | One expander per parameter, showing the definition, the evidence to record and the Annexure C source |
| Evidence grades A / B / C / Unknown (C adds 20, Unknown scores 100) and completeness (2.5) | Per parameter. A new unit starts as all Unknown, so it scores 100 |
| Purposes P1 to P7 (Annexure A); the least favourable purpose sets E5 | E5 |
| Factor scores and QRS = E^0.4 × M^0.2 × S^0.4 (3.5) | Live at the top of each unit |
| Application gate, timing gate, HNDL / TNFL / Fleet / Ecosystem indicators, override rules, boundary rule, quick wins, order of application (2.4) | Applied automatically, with each rule written into the assessment record |
| Shared trust service gets the highest category of its dependents (2.4.3, 3.3.4) | Declare dependencies under "Depends on" |
| Priority Categories I to IV with indicative actions (2.3.2) | **3 · Results & priority plan** |
| Re-run at Z = 2033, listing units that change category (2.3.3) | **3 · Results**, sensitivity table |
| QRA-C candidates, vendor readiness register, ecosystem list, third-party interface register (2.6, 2.7) | **4 · Registers & reports** |
| Control gaps (1.3) | Per unit; gap (a) takes the unit out of scoring and refers it to cyber risk management |
| Governance roles and review separation (2.7) | Owners / answered-by / reviewed-by fields, with a warning when the same function reviews its own answers |
| Board reporting | Excel workbook, board summary (Markdown), CSV register, and JSON that can be re-opened |

Helpers derive the band from facts where the criteria are numeric. They are built in for Endurance (years), Application of cryptography (purposes) and Lead time (months against Z). You can switch them on for Value (shares), Existing exposure (path and years), Governance of change (integrations, windows, approvals), External readiness (stage, leverage, verification) and Amount at risk (one-week forgery loss as a share of net worth).

## Verification against the framework

`tests/test_engine.py` reproduces:

- the illustrative weights for a digital-first, systemic, vendor-heavy bank (para 2.3.5), and checks that every one of the 128 profile combinations stays within the permitted ranges;
- all eight worked examples in Chapter 4: factor scores, Quantum Risk Score, category, indicators, overrides, the boundary rule (4.5), the quick win (4.6) and the timing gate with latest start year 2027 (4.8);
- the Existing exposure bands of Table 16 (one to three, four to ten, and more than ten years).

| Example | E | M | S | QRS | Category |
|---|---|---|---|---|---|
| 4.1 Retail internet and mobile banking | 81.9 | 65.1 | 82.1 | 78.3 | I |
| 4.2 Depository participant | 86.3 | 75.3 | 77.6 | 80.5 | I |
| 4.3 Life insurance policy administration | 84.4 | 62.8 | 68.1 | 73.0 | II |
| 4.4 Cooperative bank, hosted core | 86.2 | 77.2 | 73.8 | 79.2 | I |
| 4.5 ATM, POS and card estate | 74.4 | 85.5 | 73.3 | 76.0 | I (boundary rule) |
| 4.6 Internet-facing ADCs | 78.6 | 19.4 | 79.4 | 59.7 | II, quick win |
| 4.7 Partner API gateway | 80.5 | 67.3 | 70.1 | 73.5 | II |
| 4.8 Internal MIS | 18.9 | 19.6 | 7.3 | 13.0 | IV (timing gate) |

Every figure matches the December 2026 text exactly, with factor scores and the QRS rounded half up to one decimal as the framework prints them. The tests also check each example's indicators and overrides.

All examples can be loaded from the sidebar, along with a demo portfolio built from 4.1, 4.6, 4.7 and 4.8.

## Interpretations

Where the text left room, the app made the choices below. They are also listed in the app (Overview, then "Interpretations") and in the Excel export.

1. **Lead time completion year** is the current year plus the elapsed time rounded up to whole years. For example, 6 months from 2026 is 2027, as in example 4.6. Margin bands: 4 or more years before Z is up to 20; 2 to 3 years is 21 to 40; 0 to 1 is 41 to 60; 1 to 2 years after Z is 61 to 80; more than 2 years after is 81 to 100.
2. **Rounding**: factor scores, contributions and the QRS are rounded half up to one decimal, as the worked examples print them (4.2 Remediation 75.25 is 75.3). Category thresholds are tested on the rounded QRS.
3. **Existing exposure years** are whole years: the current year less the year the path was adopted (Table 16).
4. **Boundary window** is threshold − 2.0 ≤ score < threshold. A unit moves up one category at most.
5. **TNFL purposes** are P4 and P6, the two that Annexure A marks as trust-now-forge-later. **HNDL purposes** are P1, P3 and P7.
6. **Indicators, gates, overrides and quick wins** use evidence-adjusted scores (C adds 20, Unknown is 100).
7. **Timing gate**: if Endurance or Lead time is Unknown, or no date can be estimated, the gate is not applied, because that is the conservative choice. Permanent endurance never passes the gate.
8. **Ecosystem indicator** is set by the definition in Table 8. Example 4.2's text lists it, though the summary in Table 40 leaves it out; the app follows the example text. It only matters through the boundary rule.
9. **E5 with no purpose recorded** counts as Unknown (100), so a blank answer can't trigger the application gate.
10. **Field hardware, shared trust and MII units** pass the application gate only with Grade A evidence for E5 (para 2.4.6).
11. **Shared trust services** are the four named kinds plus any unit with Network of dependents ≥ 80. Each takes at least Category II and the highest category of its declared dependents, repeated until nothing changes.
12. **External readiness helper**: stage 3 or 4 with only partial verification is placed in 41 to 60. An unverifiable stage counts as stage 1.
13. **Z = 2033 run**: the Lead time band is re-derived, and the assessor's score keeps the same position within the new band.
14. **Regulator-directed weight adjustments** within permitted ranges are not modelled.

QRA-C (the Comprehensive Assessment) has not been issued yet. The app lists QRA-C candidates but does not implement QRA-C.

## Files

```
app.py               Streamlit interface
qra/framework.py     Parameters, criteria, weights, profile rules, purposes, categories (from the PDF)
qra/engine.py        Scoring engine (weights, bands, gates, indicators, overrides, portfolio, sensitivity)
qra/examples.py      The eight worked examples of Chapter 4
tests/               Engine tests against the PDF and a headless test of every page
```

Assessments are kept in the browser session. Use **Save assessment (.json)** to keep the record and **Open a saved assessment** to continue later. Nothing is sent anywhere.
