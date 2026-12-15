"""The eight worked examples of Chapter 4, entered exactly as the framework records them (all Grade A)."""
from .engine import new_assessment, new_unit
from .framework import PARAM_ORDER

# Scores in PARAM_ORDER: E1..E6, M1..M6, S1..S6
EXAMPLES = {
    "4.1": dict(
        name="Retail internet and mobile banking",
        description="Mobile app and browser channel for about 4 crore customers; TLS 1.2/1.3 at an API gateway; "
                    "certificate pinning; shared identity service; RS256 session tokens; 10-year retention; on the "
                    "public internet since the mid-2000s; remediation about 3 years.",
        profile=["digital_first", "systemic", "vendor_heavy"],
        scores=[98, 88, 95, 96, 58, 55, 58, 55, 60, 95, 75, 50, 95, 58, 78, 78, 98, 92],
        months=36, years=10, purposes=["P1", "P2"],
        expected=dict(E=81.9, M=65.1, S=82.1, Q=78.3, cat=1, ind={"HNDL"},
                      ov={"Harvest exposure", "Shared trust service"})),
    "4.2": dict(
        name="Depository participant and electronic delivery instructions",
        description="About 25 lakh demat accounts; delivery instructions signed under the depository's scheme with "
                    "HSM keys and forwarded over a leased line; the depository's specification governs the "
                    "signature scheme; remediation about 5 years.",
        profile=["digital_first", "long_life", "signature"],
        scores=[85, 98, 76, 78, 94, 74, 95, 78, 72, 55, 76, 70, 78, 75, 78, 76, 58, 96],
        months=60, permanent=True, purposes=["P4", "P1"], ecosystem="Depository",
        expected=dict(E=86.3, M=75.3, S=77.6, Q=80.5, cat=1, ind={"HNDL", "TNFL", "Ecosystem"},
                      ov={"Forgery exposure"})),
    "4.3": dict(
        name="Life insurance policy administration",
        description="About 60 lakh policies with terms up to 40 years on a vendor-supplied system; signed "
                    "electronic policies; proposal forms with health data; portals on the public internet since 2012; "
                    "remediation about 4 years.",
        profile=["long_life", "vendor_heavy", "signature"],
        scores=[85, 100, 55, 86, 92, 72, 74, 35, 70, 52, 56, 76, 96, 52, 32, 76, 54, 94],
        months=48, years=40, purposes=["P4", "P3"],
        expected=dict(E=84.4, M=62.8, S=68.1, Q=73.0, cat=2, ind={"HNDL", "TNFL"},
                      ov={"Harvest exposure", "Forgery exposure"})),
    "4.4": dict(
        name="Cooperative bank on a hosted core banking system",
        description="District cooperative bank, about 8 lakh customers, hosted core reached over the public "
                    "internet through VPN tunnels since 2015; provider at stage 0 and unverifiable; remediation about 6 years.",
        profile=["vendor_heavy", "small"],
        scores=[95, 92, 95, 82, 58, 98, 90, 38, 72, 80, 58, 100, 95, 75, 55, 70, 100, 55],
        months=72, years=12, purposes=["P1"],
        expected=dict(E=86.2, M=77.2, S=73.8, Q=79.2, cat=1, ind={"HNDL"},
                      ov={"Harvest exposure", "Shared trust service"})),
    "4.5": dict(
        name="ATM, POS and card estate",
        description="About 3 crore cards (5-year validity), 12,000 ATMs, 3 lakh POS terminals; remote key loading, "
                    "chip offline data authentication, TLS to the switch; reissuance bounds remediation at about "
                    "6 years.",
        profile=["digital_first", "systemic", "vendor_heavy", "hardware"],
        scores=[74, 55, 76, 78, 76, 95, 96, 98, 95, 56, 92, 72, 58, 95, 78, 76, 52, 76],
        months=72, years=5, purposes=["P7", "P1"], ecosystem="Card scheme", field_hardware=True,
        reissuance_floor="Card reissuance cycle: 5 years",
        expected=dict(E=74.4, M=85.5, S=73.3, Q=76.0, cat=1, ind={"Fleet", "Ecosystem"}, ov={"Field hardware"})),
    "4.6": dict(
        name="Internet-facing application delivery controllers",
        description="Pair of ADCs terminating all customer TLS; current firmware supports hybrid key exchange, "
                    "enabled by configuration after a completed test; remediation about 6 months.",
        profile=["digital_first", "systemic", "vendor_heavy"], unit_type="Network or perimeter transport layer",
        scores=[98, 88, 95, 96, 58, 32, 15, 32, 12, 35, 10, 15, 80, 58, 78, 78, 98, 92],
        months=6, years=10, purposes=["P1"],
        expected=dict(E=78.6, M=19.4, S=79.4, Q=59.7, cat=2, ind={"HNDL"}, ov={"Harvest exposure"},
                      quick_win=True)),
    "4.7": dict(
        name="Partner API gateway",
        description="APIs for about 200 fintech, aggregator and co-lending partners; certificates and signed "
                    "requests; partners' cryptography cannot be verified; remediation of the bank's side about "
                    "3 years.",
        profile=["digital_first", "systemic", "vendor_heavy"],
        scores=[95, 78, 78, 72, 90, 55, 78, 32, 56, 74, 54, 96, 78, 76, 52, 76, 56, 92],
        months=36, years=8, purposes=["P4", "P1"],
        expected=dict(E=80.5, M=67.3, S=70.1, Q=73.5, cat=2, ind=set(), ov=set())),
    "4.8": dict(
        name="Internal management information system",
        description="Internal dashboards of branch performance in the data centre; staff authentication; data "
                    "loses sensitivity within about a year; remediation about 1 year.",
        profile=["systemic", "vendor_heavy"],
        scores=[10, 15, 12, 8, 30, 35, 30, 10, 28, 5, 12, 25, 10, 5, 8, 6, 10, 5],
        months=12, years=1, purposes=["P2"],
        expected=dict(E=18.9, M=19.6, S=7.3, Q=13.0, cat=4, ind=set(), ov=set(), gate="Timing gate")),
}


def example_unit(key: str) -> dict:
    ex = EXAMPLES[key]
    u = new_unit(f"[{key}] {ex['name']}")
    u["description"] = ex["description"]
    u["unit_type"] = ex.get("unit_type", "Application")
    u["field_hardware"] = ex.get("field_hardware", False)
    u["reissuance_floor"] = ex.get("reissuance_floor", "")
    u["notes"] = f"Worked example {key} from the framework (Chapter 4)."
    for pid, s in zip(PARAM_ORDER, ex["scores"]):
        p = u["params"][pid]
        p.update(score=s, grade="A", reason=f"As recorded in worked example {key}.")
        p["band"] = 0 if s <= 20 else 1 if s <= 40 else 2 if s <= 60 else 3 if s <= 80 else 4
    u["params"]["E2"]["h"] = dict(years=ex.get("years"), permanent=ex.get("permanent", False))
    u["params"]["E5"]["h"] = dict(purposes=list(ex["purposes"]))
    u["params"]["E6"]["h"] = dict(months=ex["months"], no_estimate=False)
    if ex.get("ecosystem"):
        u["params"]["M1"]["h"] = dict(ecosystem=True, body=ex["ecosystem"])
    return u


def example_assessment(key: str) -> dict:
    a = new_assessment()
    a["institution"] = f"Worked example {key}: {EXAMPLES[key]['name']}"
    a["current_year"], a["planning_year"] = 2026, 2029
    for k in EXAMPLES[key]["profile"]:
        a["profile"][k] = True
    a["units"] = [example_unit(key)]
    return a


def demo_bank() -> dict:
    """A small portfolio for a large private bank (digital-first, systemic, vendor-heavy) built from
    examples 4.1, 4.6, 4.7 and 4.8, with the retail channel depending on the ADCs and partner gateway."""
    a = new_assessment()
    a["institution"] = "Demo: large private bank (examples 4.1, 4.6, 4.7, 4.8)"
    # Note: 4.8 is recomputed under this bank's profile, so its factor scores differ slightly from the PDF.
    a["current_year"], a["planning_year"] = 2026, 2029
    for k in ["digital_first", "systemic", "vendor_heavy"]:
        a["profile"][k] = True
    units = [example_unit(k) for k in ("4.1", "4.6", "4.7", "4.8")]
    units[0]["depends_on"] = [units[1]["id"]]
    a["units"] = units
    return a
