# ShopFast — Data Quality Policy (1 page)

**Version** 1.0 · **Owner** Chief Data Officer (CDO) · **Approved by the Data Council on** 2026-12-02 · **Review** every 12 months

## 1. Purpose
Following the November "cents incident"—where an unannounced unit change in the payments feed multiplied reported revenue by 100—ShopFast establishes this policy to prevent corrupted data from reaching business reporting and financial statements. It defines mandatory data quality ownership, rules, and escalation standards so that data is reliable, traceable, and safe before use.

## 2. Scope
- **Covered:** All **Gold** datasets (certified reporting tables, executive dashboards, regulatory/financial reports) and **Silver** datasets (cleansed, conformed domain tables feeding Gold models or cross-team products such as payments and orders).
- **Excluded:** **Bronze** raw ingestion landing zones (subject only to technical ingestion checks) and temporary **Sandbox** / ad-hoc exploration tables (which must never be used for production decisions).

## 3. Principles (policy = WHAT, not HOW)
1. **Named Accountability:** Every Silver and Gold data product must have an assigned Business Owner and Data Steward before moving to production.
2. **Shift-Left Prevention:** Data quality rules and schemas are formalized in versioned Data Contracts at the source; breaking changes are blocked prior to deployment.
3. **Fit-for-Purpose Thresholds:** Quality expectations are measurable, documented, and proportional to business criticality.
4. **Quarantine Over Corruption:** Records failing critical contract or quality checks must be quarantined rather than silently polluting downstream Gold dashboards.
5. **Continuous Transparency:** Quality metrics, SLA adherence, and active incidents are tracked via shared KPIs and visible to all consumers.

## 4. Standards (measurable rules that apply everywhere)
| Dimension | Standard | Threshold |
|---|---|---|
| Completeness | Primary keys, foreign keys, and mandatory business fields contain no null or missing values. | **100%** for primary keys; **$\ge$ 99%** for mandatory fields |
| Uniqueness | Primary keys and business identifiers uniquely identify a single record without duplicates. | **100%** unique records |
| Validity | Values conform to defined data types, formats (ISO-8601 dates, ISO-4217 currencies), units, and allowed domain lists. | **100%** conformance (0 invalid values) |
| Timeliness | Datasets are delivered and refreshed within the schedule and latency defined in their Data Contract SLA. | **$\ge$ 99%** on-time delivery (before 06:00 Europe/Paris for daily feeds) |

## 5. Roles (RACI)
| Activity | Owner | Steward | Custodian | Data Council |
|---|---|---|---|---|
| Define quality rules & business thresholds | **A** | **R** | **C** | **I** |
| Implement automated tests & CI contract gates | **I** | **C** | **A / R** | **I** |
| Monitor daily runs & triage quality alerts | **I** | **A / R** | **C** | **I** |
| Approve breaking changes & schema migrations | **A / R** | **C** | **C** | **I** |
| Ratify policy & review governance KPIs | **C** | **I** | **I** | **A / R** |

## 6. Incident handling
All quality failures follow the **CTP 2 Incident Severity Matrix** (unbooks/incident_severity_matrix.md):
- **SEV-1 (Critical — Financial/Regulatory impact, e.g., unit error on Gold revenue):** Immediate quarantine of the batch; Data Steward, Domain Owner, and CDO alerted within **15 minutes**; mitigation/rollback within **4 hours**.
- **SEV-2 (High — SLA breach or Silver model failure blocking downstream):** Alert sent to Data Steward and Custodian within **1 hour**; resolution within **1 business day**.
- **SEV-3 (Low — Minor warning or non-blocking anomaly):** Logged in the issue tracker and resolved within **5 business days**.

## 7. Procedures (HOW — links)
- **Data Contracts & CI Gates:** contracts/ repository & .github/workflows/data-contracts.yml
- **Automated Quality Suites:** shopfast-kit/expectations/ (Great Expectations & dbt tests)
- **Incident & Quarantine Runbooks:** unbooks/data_quality_incident_response.md & unbooks/ctp2_severity_table.md

## 8. Exceptions and review
- **Granting Authority:** Temporary exceptions to any standard in Section 4 require joint written approval from the **Domain Owner** and the **Chief Data Officer (Data Council chair)**, with a documented mitigation plan.
- **Duration:** Exceptions are strictly time-bound to a maximum of **30 calendar days** (non-renewable without Data Council escalation) and must be flagged as a known limitation in the dataset's Data Contract.
