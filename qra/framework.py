"""
Constants of the Quantum Risk Assessment Framework (NITI Aayog & DSCI, December 2026),
Simple Assessment (QRA-S). Paragraph and table numbers refer to that document.

Band index convention used throughout the app:
    0 = "Up to 20" (1-20), 1 = 21-40, 2 = 41-60, 3 = 61-80, 4 = 81-100
"""

FRAMEWORK_NAME = "Quantum Risk Assessment Framework (NITI Aayog & DSCI, Dec 2026) - QRA-S"

BANDS = [(1, 20), (21, 40), (41, 60), (61, 80), (81, 100)]
BAND_LABELS = ["Up to 20", "21 to 40", "41 to 60", "61 to 80", "81 to 100"]
BAND_NAMES = ["Low", "Low to moderate", "Moderate", "Moderate to high", "High"]  # Table 3

# ---------------------------------------------------------------------------
# Priority Categories (para 2.3.2, Table 4). Lower number = higher priority.
# ---------------------------------------------------------------------------
CATEGORY_THRESHOLDS = {1: 78.0, 2: 45.0, 3: 20.0}  # lower bound of categories I, II, III
CATEGORIES = {
    1: dict(roman="I", name="Immediate action", range="78.0 to 100",
            meaning="The application is highly exposed and severe in consequence",
            action="Initiate a quantum resiliency programme within the current quarter; open formal "
                   "engagement with the vendors and ecosystem bodies concerned"),
    2: dict(roman="II", name="Planned action", range="45.0 to 77.9",
            meaning="The application is materially exposed or severe in consequence",
            action="Build quantum resilience for this application in the next annual plan; monitor vendor roadmaps"),
    3: dict(roman="III", name="Lifecycle remediation", range="20.0 to 44.9",
            meaning="Exposure or consequence is bounded",
            action="Apply the institution's crypto-agility standard at the next scheduled upgrade; reassess annually"),
    4: dict(roman="IV", name="Monitoring", range="Below 20.0",
            meaning="Negligible quantum exposure or consequence",
            action="Record; reassess annually or on any change. If placed here by the timing gate, "
                   "begin remediation by the recorded year"),
}
CATEGORY_COLOURS = {1: "#B42318", 2: "#DC6803", 3: "#CA8A04", 4: "#3F7E44"}

DEFAULT_PLANNING_YEAR = 2029      # para 2.3.3 sector default
SENSITIVITY_PLANNING_YEAR = 2033  # every assessment is also run with Z = 2033
FACTOR_EXPONENTS = {"E": 0.4, "M": 0.2, "S": 0.4}  # para 3.5
QUICK_WIN = dict(exposure_min=75.0, severity_min=75.0, remediation_max=40.0)  # para 2.4.5
BOUNDARY_WINDOW = 2.0  # para 2.4.4
COMPLETENESS_THRESHOLD = 0.70  # para 2.5

# ---------------------------------------------------------------------------
# Evidence grades (para 2.5, Table 10)
# ---------------------------------------------------------------------------
GRADES = {
    "A": dict(name="A: Verified", basis="Discovery tool output, configuration export, network flow record, "
              "contract clause, documented retention rule or vendor release note",
              treatment="Level used as recorded"),
    "B": dict(name="B: Attested", basis="Owner statement supported by partial documentation",
              treatment="Level used as recorded; evidence completed before QRA-C"),
    "C": dict(name="C: Estimated", basis="Owner judgement without supporting evidence",
              treatment="The estimated score is raised by 20, to a maximum of 100"),
    "U": dict(name="Unknown", basis="The owner cannot answer",
              treatment="A score of 100 is recorded until evidence is supplied"),
}

# ---------------------------------------------------------------------------
# Factors and parameters (Chapter 3)
# ---------------------------------------------------------------------------
FACTORS = {
    "E": dict(name="Exposure", acronym="REVEAL", question="What would a quantum attack reveal?"),
    "M": dict(name="Remediation", acronym="CHANGE", question="What would have to change to prevent it?"),
    "S": dict(name="Severity", acronym="DAMAGE", question="What would the damage be if it were not prevented?"),
}

# Each parameter: factor, name, standard weight, permitted range, definition, evidence, sources (Annexure C),
# criteria by band index 0..4 (index 0 = up to 20).
PARAMETERS = {
    # ------------------------------ EXPOSURE (REVEAL) ------------------------------
    "E1": dict(
        factor="E", name="Route", para="3.2.1", weight=20, range=(10, 30),
        definition="The network path over which the protected traffic and stored data travel, and hence which "
                   "parties can record the ciphertext today (HNDL threat). The Route level is set by the "
                   "least-protected segment through which the traffic or its copies travel. A segment carried within "
                   "a link encryptor, tunnel or VPN is treated as protected only when (1) the link encrypts traffic "
                   "with a symmetric cipher using a 256-bit key, (2) the keys for that cipher are established by "
                   "quantum-resilient algorithms or supplied by QKD, and (3) the endpoints are authenticated by "
                   "quantum-resilient means (including the classical channel between QKD devices).",
        evidence="Network diagram or flow record for each external interface; backup and replication destinations "
                 "for each protected segment; the link encryption configuration showing the cipher; the source of "
                 "keys; and the authentication of endpoints.",
        sources="Network architecture diagrams; firewall and flow records; backup and replication configuration; "
                "link encryption configuration, including the cipher, key source and endpoint authentication",
        criteria=[
            "All protected traffic and data remain within institution-controlled networks and facilities",
            "Internal, with encrypted backups or replicas held by a contracted provider",
            "Protected traffic crosses partner, vendor or cloud networks under contract, including leased lines",
            "Secure partner networks for all of the traffic",
            "Protected traffic crosses the public internet, or stored data is held by a third party outside the "
            "institution's control",
        ]),
    "E2": dict(
        factor="E", name="Endurance", para="3.2.2", weight=20, range=(10, 30),
        definition="The number of years for which the data or signatures protected by the application remain "
                   "sensitive after their creation, as determined by regulatory retention and by the nature of the "
                   "information. Endurance is the principal determinant of harvest-now-decrypt-later exposure.",
        evidence="The applicable retention rule and the number of years recorded in the questionnaire.",
        sources="Records retention schedule; product terms; backup retention settings; data classification register",
        criteria=[
            "Under two years: session data, one-time passwords, short-lived tokens, market data",
            "Two to up to four years",
            "Four to up to seven years: transaction logs, order books, correspondence",
            "Seven to up to ten years: most regulatory retention periods",
            "Ten years or more, or permanent: know-your-customer and identity records, loan and policy files, demat "
            "holdings, executed contracts, long-lived keys and certificates",
        ]),
    "E3": dict(
        factor="E", name="Value", para="3.2.3", weight=15, range=(5, 25),
        definition="The attractiveness of the application as a target for an adversary whose quantum capability is "
                   "scarce, judged by the volume and concentration of valuable material it produces. Measured as two "
                   "shares of the institution - customer share and value share - and placed in the band of the "
                   "HIGHER of the two (not added or averaged). Criteria are proportional to the institution.",
        evidence="Customer share and value share, each with its source and measurement date; the share that sets the "
                 "band; a statement of the value of the material to an external party.",
        sources="Transaction volume reports; customer counts by system",
        criteria=[
            "Under 1 per cent; not a plausible early target",
            "1 per cent to under 5 per cent; low value per record",
            "5 per cent to under 25 per cent; a segment of customers or a line of business",
            "25 per cent to under 50 per cent, or high value per record, but not the institution's most "
            "concentrated store",
            "50 per cent or more, or the institution's most concentrated store of customer, transaction or "
            "ownership data",
        ]),
    "E4": dict(
        factor="E", name="Existing exposure", para="3.2.4", weight=10, range=(5, 20),
        definition="The period for which the application's protected material has already been available for "
                   "recording on the path assessed under Route. This is exposure that remediation cannot remove; "
                   "disclosure of historical data should be treated as residual risk. Years are counted as the current year "
                   "less the year in which the path was adopted.",
        evidence="Year of go-live and year of adoption of the current path.",
        sources="Go-live date; change history of external interfaces",
        criteria=[
            "Under one year on the assessed path, or the path is internal",
            "One to three years on partner networks",
            "Four to ten years on partner networks, or one to three years on the public internet",
            "Four to ten years on the public internet, or more than ten years on partner networks",
            "More than ten years on the public internet, or archives already held by third parties",
        ]),
    "E5": dict(
        factor="E", name="Application of cryptography", para="3.2.5", weight=20, range=(10, 30),
        definition="The purpose that public-key cryptography serves, classified under the seven purposes in "
                   "Annexure A. Where an application serves several purposes, the least favourable purpose sets the "
                   "band. A purpose that uses quantum-resilient algorithms (alone or hybrid), confirmed with Grade A "
                   "evidence, is not recorded; where every purpose is so confirmed the unit is remediated and the "
                   "application gate applies.",
        evidence="The purpose codes applicable and the protocol or product carrying each.",
        sources="Architecture documents; TLS scans; certificate inventory; code and configuration review",
        criteria=[
            "Symmetric cryptography and hash functions only (or remediated)",
            "Authentication only: logins, client certificates, device binding",
            "Session key establishment for recordable sessions, or code and firmware signing",
            "Encryption of data at rest, or key wrapping",
            "Non-repudiation signatures, or a certificate authority",
        ]),
    "E6": dict(
        factor="E", name="Lead time", para="3.2.6", weight=15, range=(5, 25),
        definition="The margin between the expected completion of remediation and the planning year. Its single "
                   "input is the elapsed time to remediate, estimated by the owner from the constraints recorded "
                   "under Governance of change. Current year + elapsed time = expected completion year, compared "
                   "with the planning year. Endurance is NOT an input here (it is used in the timing gate).",
        evidence="Current year; estimated elapsed time to remediate, in months, with its basis; expected completion "
                 "year; planning year of the application.",
        sources="Owner estimate of elapsed time to remediate, with its basis",
        criteria=[
            "Remediation completes four years or more before the planning year",
            "Completes two to four years before the planning year",
            "Completes within two years before the planning year",
            "Completes within two years after the planning year",
            "Completes more than two years after the planning year, or no completion date can be estimated",
        ]),
    # ------------------------------ REMEDIATION (CHANGE) ------------------------------
    "M1": dict(
        factor="M", name="Control of the fix", para="3.3.1", weight=20, range=(10, 30),
        definition="Who must change the cryptography: the institution, a vendor, or a body outside both. Where "
                   "remediation depends on NPCI, a card scheme, SWIFT, an exchange, a depository, UIDAI or the "
                   "Controller of Certifying Authorities, the institution's role is to prepare and engage, and the "
                   "timeline belongs to the body concerned.",
        evidence="Statement of ownership: in-house; vendor with contract reference; or ecosystem body with "
                 "specification reference.",
        sources="Application register; contracts; ecosystem specifications",
        criteria=[
            "Consumed from a public cloud or managed platform whose provider has published a quantum-resilience "
            "roadmap; the change is delivered upstream and adopted by configuration",
            "Developed in-house on vendor platforms or libraries under current support; the change is delivered via "
            "platform or library updates",
            "Developed and hosted wholly in-house with no upstream provider, or vendor-supplied with a dated roadmap",
            "Vendor-supplied and maintained, with no dated roadmap",
            "Vendor with no statement or product at the end of life; or remediation depends on the ecosystem body",
        ]),
    "M2": dict(
        factor="M", name="Hardware and key material", para="3.3.2", weight=15, range=(5, 25),
        definition="Whether the cryptography, or the keys on which it depends, reside in hardware or in objects "
                   "distributed to customers and branches (HSM firmware, EMV chips, POS terminals, ATMs, signature "
                   "tokens, network appliances) that cannot be changed by a software release.",
        evidence="Inventory of hardware holding keys or performing cryptography, with firmware status.",
        sources="Hardware security module inventory; card and device inventory; asset register",
        criteria=[
            "All cryptography in software under the institution's control",
            "Keys in HSMs that can be changed by policy without a firmware release",
            "Keys in HSMs or appliances that the vendor can update by firmware within a release cycle",
            "Appliances or an HSM line requiring scheduled physical refresh, or with no quantum-resilient firmware "
            "yet announced",
            "Cryptography on cards, tokens, terminals, ATMs or appliances in the field requiring physical "
            "replacement or reissuance",
        ]),
    "M3": dict(
        factor="M", name="Agility", para="3.3.3", weight=20, range=(10, 30),
        definition="The ease with which the application can change algorithms, key sizes and protocols without "
                   "redesign. Answer three questions: (1) Are algorithms selected by configuration or policy? "
                   "(2) Are the cryptographic libraries maintained and current? (3) Has a hybrid or quantum-resilient "
                   "option been tested end-to-end through the production path, including load balancers, firewalls "
                   "and inspection appliances?",
        evidence="Answers to the three questions, with library versions.",
        sources="Library inventory; software bill of materials; results of end-to-end hybrid tests",
        criteria=[
            "Algorithms set by policy; libraries current; hybrid or quantum-resilient option available",
            "Algorithms set by policy and libraries current; no hybrid option yet",
            "Algorithms fixed in software that is maintained and released",
            "Algorithms fixed in a protocol defined by the application",
            "Cryptography in unmaintained code, or fixed by an external specification outside the institution's "
            "control",
        ]),
    "M4": dict(
        factor="M", name="Network of dependents", para="3.3.4", weight=15, range=(5, 25),
        definition="The number of other applications that rely on this one for cryptography, identity, keys or "
                   "trust, and that cannot be remediated until it is. A shared service takes the highest Priority "
                   "Category of any application that depends on it.",
        evidence="Dependency register with the count of consuming systems.",
        sources="Dependency map; configuration management database relationships; integration register",
        criteria=[
            "No dependent systems",
            "One or two named dependent systems",
            "Several named dependent systems",
            "A line of business depends on the application",
            "A shared service used across the enterprise: identity, public key infrastructure, HSM, gateway, "
            "messaging, payment switch",
        ]),
    "M5": dict(
        factor="M", name="Governance of change", para="3.3.5", weight=15, range=(5, 25),
        definition="The structural constraints that govern a cryptographic change: integrations, release windows, "
                   "approvals and external recertification. Where integrations, change windows and approvals point "
                   "to different bands, the HIGHER band applies. The resulting elapsed time is recorded once under "
                   "Lead time.",
        evidence="Count of integrations; release and change-window calendar; internal and external approvals and "
                 "certifications required.",
        sources="Change calendar; release history; certification requirements of payment networks and exchanges",
        criteria=[
            "Up to 4 integrations; monthly or more frequent change windows; internal approval only; tested rollback "
            "available",
            "5 to 19 integrations; monthly or more frequent change windows; internal approval only",
            "20 to 50 integrations; quarterly change windows",
            "More than 50 integrations; half-yearly change windows; or regulatory notification required",
            "Core or mainframe platform; annual change windows; or recertification by a payment network, card "
            "scheme, exchange or depository",
        ]),
    "M6": dict(
        factor="M", name="External readiness", para="3.3.6", weight=15, range=(5, 25),
        definition="The vendor's stage of quantum-resilient support for the product (stage 0 no statement; 1 "
                   "statement of intent without dates; 2 published roadmap with a date; 3 quantum-resilient or hybrid "
                   "support in a current release; 4 enabled by default in the version in use), the institution's "
                   "contractual leverage over the date, and whether it can verify the vendor's or partner's "
                   "cryptography (para 2.6). A readiness stage that cannot be verified is treated as stage 1. Where "
                   "two bands overlap, the higher band takes precedence.",
        evidence="Vendor statement, roadmap or release note; contract term; assessment of leverage. Verification "
                 "evidence under para 2.6: Cryptography Bill of Materials, observed negotiation on the interface, key "
                 "custody and revocation, test results, and compromise notification clause.",
        sources="Vendor statements and roadmaps; contracts and renewal dates; verification evidence under para 2.6",
        criteria=[
            "In-house, or vendor at stage 3 or 4 with verification complete under para 2.6",
            "Vendor at stage 2, with a date within the lead time, contractual leverage to hold it, and the right to "
            "verify",
            "Vendor at stage 2 with leverage, but the date is uncertain, or verification is partial",
            "Vendor at stage 2 without leverage, or stage 1; the counterparty's cryptography cannot be verified",
            "Vendor at stage 0 or product at end of life, or the application exchanges payment instructions, "
            "customer data or credentials with a counterparty whose cryptography and key management the "
            "institution cannot verify",
        ]),
    # ------------------------------ SEVERITY (DAMAGE) ------------------------------
    "S1": dict(
        factor="S", name="Data and customers", para="3.4.1", weight=20, range=(10, 30),
        definition="The proportion of the customer base whose data the application handles and the sensitivity of "
                   "that data, from PII to identity, biometric, health and complete financial records. Reach and "
                   "sensitivity compound.",
        evidence="Customer share; data classification.",
        sources="Data classification register; DPDP Act records",
        criteria=[
            "Internal users; no personal data",
            "A customer segment, contact data only",
            "A customer segment, standard personal and financial data",
            "The majority of the customer base, standard personal and financial data",
            "The majority of the base has a complete financial history, or know-your-customer, biometric or health "
            "data at any scale",
        ]),
    "S2": dict(
        factor="S", name="Amount at risk", para="3.4.2", weight=20, range=(10, 30),
        definition="Materiality measured as the one-week forgery loss as a percentage of the institution's net "
                   "worth (latest audited balance sheet). The one-week forgery loss is the value of instructions or "
                   "authorisations an adversary able to forge the application's signatures or authentication could "
                   "have accepted within seven days, after per-transaction, daily and aggregate limits and fraud "
                   "controls that do not depend on the cryptography, excluding amounts recoverable within one year. "
                   "An MII / payment system operator application that carries settlement, clearing or switching "
                   "instructions is scored in the 81 to 100 band.",
        evidence="The one-week forgery loss, with the limits and controls applied and the amounts treated as "
                 "recoverable; net worth and the date of the balance sheet; the resulting percentage.",
        sources="Treasury and payment volumes; limits; operational loss scenarios",
        criteria=[
            "No movement of funds, or under 0.01 per cent of net worth",
            "0.01 per cent to under 0.1 per cent; typically retail transactions with low limits",
            "0.1 per cent to under 0.5 per cent; typically retail transactions with limits",
            "0.5 per cent to under 1 per cent; typically high-value retail or corporate flows",
            "1 per cent or more; typically wholesale, treasury, settlement, card issuance or custody",
        ]),
    "S3": dict(
        factor="S", name="Market and systemic role", para="3.4.3", weight=20, range=(10, 30),
        definition="Whether a failure would extend beyond the institution into a payment rail, a market or a network "
                   "of counterparties, or whether the application is itself market infrastructure (level 100 by "
                   "definition).",
        evidence="Register of rail and infrastructure connections.",
        sources="Register of payment system and market infrastructure connections",
        criteria=[
            "Standalone; failure contained within the institution",
            "Shared within one line of business",
            "Shared across the institution, or connected to a rail through a sponsor or aggregator",
            "Connected to a rail as a member, where the rail's controls would contain a failure",
            "Directly connected to a rail / market infrastructure where failure would propagate; score 100 if the "
            "application is itself market infrastructure",
        ]),
    "S4": dict(
        factor="S", name="Accountability", para="3.4.4", weight=15, range=(5, 25),
        definition="The regulatory and legal obligations that a disclosure or forgery would engage: incident "
                   "reporting to CERT-In and the sector regulator, notification under the DPDP Act, licence "
                   "conditions (RBI, SEBI, IRDAI, NPCI) and critical information infrastructure requirements.",
        evidence="Applicable directions and licence conditions.",
        sources="Compliance register of applicable directions, licences and designations",
        criteria=[
            "No external obligation; internal policy or contract only",
            "Incident reporting to CERT-In only; no personal data and no sector direction specific to the application",
            "Sector directions apply, or a personal data breach would require notification under the DPDP Act",
            "Sector directions apply, and a failure would require notification of affected customers or would "
            "engage customer liability and compensation rules for unauthorised electronic transactions",
            "Designated critical information infrastructure or protected system; a licensed core function of a "
            "payment system operator or MII; or the integrity of regulatory filings or statutory records",
        ]),
    "S5": dict(
        factor="S", name="Going concern", para="3.4.5", weight=10, range=(5, 20),
        definition="Whether the business could continue to operate if the application had to be withdrawn from "
                   "service because its cryptography could no longer be trusted, and what fallback exists.",
        evidence="Business continuity tier; recovery time objective; description of fallback.",
        sources="Business continuity plan; business impact analysis; recovery time objectives",
        criteria=[
            "Non-essential; withdrawal has no effect on service",
            "A fallback exists within the recovery time objective",
            "A fallback exists but service is degraded beyond the recovery time objective",
            "A core service ceases; manual fallback available for days",
            "A core channel or service ceases; no fallback",
        ]),
    "S6": dict(
        factor="S", name="Enforceability", para="3.4.6", weight=15, range=(5, 25),
        definition="Whether the application produces signatures on which legal or financial rights depend (payment "
                   "instructions, loan agreements, contract notes, demat transfers, insurance proposals, regulatory "
                   "filings). A trusted timestamp bound to the signature reduces the historical exposure.",
        evidence="Register of signed instruments and reliance; timestamping status.",
        sources="Register of signed instruments; legal opinions on reliance; timestamping configuration",
        criteria=[
            "No signatures, or signatures without legal or financial reliance",
            "Signatures on internal audit trails only",
            "Signatures relied upon within the institution: approvals and authorisations",
            "Signatures relied upon by counterparties under the scheme or exchange rules",
            "Signatures relied upon by customers, courts or regulators: payment instructions, contracts, contract "
            "notes, demat instructions, filings",
        ]),
}

PARAM_ORDER = ["E1", "E2", "E3", "E4", "E5", "E6",
               "M1", "M2", "M3", "M4", "M5", "M6",
               "S1", "S2", "S3", "S4", "S5", "S6"]
FACTOR_PARAMS = {f: [p for p in PARAM_ORDER if p.startswith(f)] for f in "EMS"}

# ---------------------------------------------------------------------------
# Institution profile (para 2.3.4, Table 5) and adjustment rule (para 2.3.5, Table 6)
# ---------------------------------------------------------------------------
PROFILE_ATTRIBUTES = {
    "digital_first": dict(
        name="Digital-first",
        criterion="More than 70 per cent of customer interactions occur through the internet or mobile channels",
        typical="Private sector banks, brokers, and payment processors",
        raises={"E1": 5, "S5": 5},
        basis="Customer traffic crosses the public internet; withdrawal of a digital channel has no branch fallback "
              "at scale"),
    "long_life": dict(
        name="Long-life",
        criterion="Many of the records are retained beyond seven years",
        typical="Insurers, housing finance companies, depositories, registrars",
        raises={"E2": 5, "E4": 5},
        basis="Long retention extends harvest-now-decrypt-later exposure"),
    "systemic": dict(
        name="Systemic",
        criterion="Designated as a domestic systemically important bank, a market infrastructure institution, a "
                  "payment system operator or a critical information infrastructure",
        typical="The D-SIB banks, MII, clearing corporations, depositories, and NPCI",
        raises={"M4": 5, "S3": 5},
        basis="Failure propagates to members and counterparties"),
    "vendor_heavy": dict(
        name="Vendor-heavy",
        criterion="More than 60 per cent of application systems are vendor-supplied",
        typical="Most banks and insurers, cooperative banks",
        raises={"M1": 5, "M6": 5},
        basis="Remediation dates are set by vendors"),
    "hardware": dict(
        name="Hardware",
        criterion="Cards, ATMs, terminals or a substantial HSM form a large part of the business",
        typical="Card issuers and acquirers, ATM operators",
        raises={"M2": 10},
        basis="Reissuance and refresh cycles set a floor on remediation time"),
    "signature": dict(
        name="Signature",
        criterion="The business depends on digital signatures for its core transactions",
        typical="Capital markets intermediaries, depositories, and lenders using electronic execution",
        raises={"E5": 5, "S6": 5},
        basis="Trust-now-forge-later exposure on signed instruments"),
    "small": dict(
        name="Small",
        criterion="Fewer than ten lakh customers, or a cooperative, small finance or payments bank",
        typical="District cooperative banks, small non-banking financial companies",
        raises={"M1": 5, "M6": 5},
        basis="Hosted services and sponsor arrangements leave little leverage over dates"),
}

# ---------------------------------------------------------------------------
# Purposes of public-key cryptography (Annexure A, Table 40)
# ---------------------------------------------------------------------------
PURPOSES = {
    "P1": dict(name="Session key establishment", band=2, exposure="Harvest now, decrypt later",
               examples="TLS and IPsec key exchange on channels, APIs, partner links and replication"),
    "P2": dict(name="Entity authentication", band=1, exposure="Attack while in use",
               examples="Logins, client certificates, device binding, mutual TLS, card offline data authentication"),
    "P3": dict(name="Data encryption at rest and key wrapping", band=3, exposure="Harvest now, decrypt later",
               examples="RSA-wrapped data keys in backups and databases; encrypted files and mail"),
    "P4": dict(name="Signatures with legal or financial reliance", band=4, exposure="Trust now, forge later",
               examples="Payment instructions, eSign agreements, contract notes, demat instructions, electronic "
                        "policies, filings"),
    "P5": dict(name="Code, firmware and update signing", band=2, exposure="Attack while trusted",
               examples="Mobile application signing; terminal and ATM firmware; software updates"),
    "P6": dict(name="Certificate issuance", band=4, exposure="Trust now, forge later across all subordinates",
               examples="CCA Root and issuing certificate authorities; OCSP responders"),
    "P7": dict(name="Key distribution to devices", band=3, exposure="Harvest now, decrypt later of every key carried",
               examples="Remote key loading to ATMs and terminals; card personalisation; PIN encryption under a "
                        "public key"),
}
# Indicator purposes (para 2.4.2). HNDL: "a confidentiality purpose (session key establishment, encryption at rest
# or key distribution)". TNFL: "a signature or certificate purpose" - interpreted as P4 and P6 (Annexure A marks
# exactly these two as trust-now-forge-later).
HNDL_PURPOSES = {"P1", "P3", "P7"}
TNFL_PURPOSES = {"P4", "P6"}

# ---------------------------------------------------------------------------
# Assessment unit types (para 1.4, 2.2) and shared trust services (para 2.4.3)
# ---------------------------------------------------------------------------
UNIT_TYPES = ["Application", "Shared cryptographic service", "Network or perimeter transport layer"]
SHARED_TRUST_KINDS = ["Not a shared trust service", "Root or issuing certificate authority",
                      "Hardware security module estate", "Identity provider", "Key management service"]

ECOSYSTEM_BODIES = ["NPCI", "Card scheme", "SWIFT", "Stock exchange", "Clearing corporation", "Depository",
                    "UIDAI", "Controller of Certifying Authorities (CCA)", "Other"]

# Control gaps (para 1.3)
CONTROL_GAPS = {
    "a": "Carries or stores customer data, payment instructions or credentials WITHOUT cryptography "
         "(not scored under QRA-S until cryptography is introduced; that cryptography should be quantum-resilient "
         "from the outset)",
    "b": "Uses classically weak cryptography, such as RSA keys below 2048 bits, SHA-1 signatures, or TLS 1.0 or 1.1",
    "c": "Claims internal-only routing that segmentation records do not confirm",
}

# Governance (para 2.7, Table 11)
ROLES = [
    ("Board and senior management", "Hold overall accountability for quantum resiliency within existing IT and risk "
     "governance; receive the priority plan."),
    ("Chief information security officer / equivalent", "Coordinates the assessment; maintains the register and the "
     "assessment records; reports through existing governance channels"),
    ("Chief risk officer", "Owns the severity criteria and their calibration to the institution; reviews weight "
     "validation"),
    ("Chief information officer and chief technology officer", "Own the application register, the dependency map, "
     "remediation estimates and the quantum resiliency programme"),
    ("Application, business and vendor owners", "Answer the parameters for their systems with evidence; challenge "
     "scores through the assessment record"),
    ("Vendor management and procurement", "Maintain the vendor readiness register and its evidence; maintain the "
     "ecosystem list; include the clauses in Annexure B where applicable; maintain the third-party interface "
     "register"),
    ("Chief data officer or data privacy head", "Co-owns the data classification and retention records that "
     "determine Endurance and Data and customers, mapped to obligations under the DPDP Act, 2023"),
    ("Internal audit", "Reviews weight derivation, sensitivity testing and completeness scores before external "
     "reporting"),
]

RECALIBRATION_TRIGGERS = [
    "Cryptographic artefacts not previously recorded are discovered",
    "A vendor's readiness stage, roadmap or product status changes",
    "An ecosystem body publishes a specification or timetable",
    "Remediation budget, team capacity or schedule changes",
    "The institution profile changes",
    "A shared service completes remediation",
    "The planning year changes or a regulator issues its own directions",
]

# Annexure B (Table 41)
CONTRACT_CLAUSES = [
    ("Cryptographic inventory", "Delivery of a Cryptography Bill of Materials for the product or interface, updated "
     "with every major release"),
    ("Dated roadmap", "A dated roadmap for quantum-resilient support of the product in use, with notification of any "
     "change"),
    ("Crypto-agility service level", "Selection of algorithms by configuration, support for hybrid operation, and "
     "delivery of quantum-resilient updates within standard support"),
    ("Right to verify", "The right to test quantum-resilient releases in the institution's environment, to observe "
     "the algorithms negotiated on the interface, and to audit key custody"),
    ("Key custody and revocation", "Disclosure of who holds the keys and certificates that authenticate the "
     "counterparty, and the institution's ability to revoke them"),
    ("Compromise notification", "Notification of any compromise of the counterparty's keys, certificates or systems "
     "within a defined period"),
    ("Certification", "Disclosure of the certification status of cryptographic modules and of plans for "
     "re-certification"),
    ("End of life", "Notice of end of life sufficient for remediation within the institution's lead time"),
    ("Interoperability", "Participation in interoperability testing of quantum-resilient releases with the "
     "institution and the payment and market networks it connects to"),
    ("Continued support", "Support for the quantum-resilient release for the term of the contract"),
]
