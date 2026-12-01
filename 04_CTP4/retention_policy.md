# ShopFast — Data Retention Policy

**Version:** 1.0 · **Owner:** Head of Data Governance / Data Steward · **Approved by DPO on:** 2026-12-01 · **Review:** every 12 months

## 1. Purpose and scope
This policy defines how long ShopFast retains personal and operational data and how data is disposed of once that period expires, in compliance with **GDPR Article 5.1.e ("storage limitation")**, which requires personal data to be kept in a form permitting identification for no longer than necessary for the purposes for which it is processed.

It applies to all ShopFast data stores and processing environments:
* Production and raw operational schemas (`raw.*` in PostgreSQL)
* Analytical models, masked views, and data science feature tables (`analytics.*`, dbt marts, DuckDB)
* File exports and workspace extracts (CSV files, OpenRefine projects)
* Application/audit logs and database backups

## 2. Retention schedule
| Data category | Example tables | Retention period | Starts from | Legal or business reason | Action at the end (delete / anonymise / archive) |
|---|---|---|---|---|---|
| Customer account | `raw.customers`, `analytics.customers` | **3 years** (active retention) | Last customer login, order, or meaningful contact | Contract management and customer relationship (GDPR Art. 6.1.b; CNIL recommendation for inactive prospects/customers) | **Anonymise** (overwrite PII with `ERASED`/`NULL`, keep surrogate `customer_id` if linked to orders < 10 years, else **delete**) |
| Orders & invoices | `raw.orders`, `raw.order_items`, `raw.payments`, `analytics.orders` | **10 years** | End of the fiscal year in which the order/payment occurred | Statutory accounting, tax, and commercial retention obligation (French Commercial Code Art. L123-22; GDPR Art. 17.3.b) | **Archive** in restricted read-only storage after 3 years (with `card_last4` stripped), then **delete** permanently after 10 years |
| Support tickets | `raw.support_tickets` | **3 years** | Ticket closure date | Handling follow-up claims, warranty disputes, and quality assurance (GDPR Art. 6.1.b & 6.1.f) | **Anonymise / Redact** free-text fields (`subject`, `message`, `agent_notes`) and unlink personal identifiers |
| Marketing lists | `raw.marketing_campaign_export`, `analytics.v_marketing_audience` | **3 years** or until **immediate opt-out** | Date of opt-in consent or last click/interaction | Direct marketing based on consent (GDPR Art. 6.1.a & Art. 21; CNIL standard NS-048) | **Delete** immediately upon consent withdrawal (`has_marketing_consent = FALSE`) or at expiry |
| Analytics aggregates | `analytics.v_ds_churn_features`, dbt `marts` ($k \ge 5$ aggregates) | **Indefinite** (if strictly $k$-anonymous) or **3 years** (if pseudonymised) | Date of dataset generation | Business intelligence, churn modeling, and statistical reporting (GDPR Art. 5.1.b & Recital 26) | **Keep** if verified $k$-anonymous ($k \ge 5$, no direct/HMAC link); **delete** pseudonymised feature snapshots after 3 years |
| Logs & backups | `governance.erasure_log`, PostgreSQL WAL/backups, app logs | **30 days** (DB backups) · **12 months** (security/app logs) · **5 years** (`governance.erasure_log`) | Creation timestamp | Disaster recovery, security auditing, and proof of GDPR DSAR compliance (GDPR Art. 5.2 accountability) | **Delete** automatically via rolling retention; `governance.erasure_log` stores **zero PII** (request reference & row counts only) |

## 3. Legal hold
Automatic deletion or anonymisation is **suspended (Legal Hold)** whenever data is required for:
* Ongoing or reasonably anticipated **litigation or customer disputes** (e.g., chargebacks, formal legal claims)
* **Regulatory audits or tax inspections** (e.g., DGFiP, CNIL investigation)
* **Law enforcement or judicial requisitions** (police