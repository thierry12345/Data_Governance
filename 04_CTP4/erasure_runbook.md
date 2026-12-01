# Erasure runbook — request DSAR-2026-014 (Camille Rousseau)

**Deadline:** one month from receipt (GDPR art. 12.3) → **2027-01-01** (received 2026-12-01)
**Owner of the decision:** Data Owner / Head of Customer Operations   **DPO informed on:** 2026-12-01   **Executed by (custodian):** Data Engineer (shopfast_admin)

## 1. Identify the person (all accounts!)
| System / table | How we searched | IDs found |
|---|---|---|
| raw.customers | `SELECT customer_id, first_name, last_name, email FROM raw.customers WHERE LOWER(email) LIKE '%camille%' OR LOWER(last_name) LIKE '%rousseau%';` | **`10423`** (primary) and **`11233`** (duplicate account with uppercase surname `ROUSSEAU` and same email) |

## 2. Inventory of her data (use lineage from CTP 3 + your inventory from the CM 2 lab)
| Where | What | Action: DELETE / ANONYMISE / KEEP | Legal reason if kept | Rows |
|---|---|---|---|---|
| raw.customers | Identity, email, phone, birth_date, address, consent | **ANONYMISE** (overwrite PII with `ERASED` / `NULL`, set consent `false`, keep `customer_id` key for accounting integrity) | Referential link for 10-year invoice retention (GDPR Art. 17.3.b) | 2 |
| raw.orders | Order dates, statuses, amounts | **KEEP** (linked only to anonymised IDs `10423` / `11233`) | Statutory accounting & tax obligation: 10 years (French Commercial Code Art. L123-22 / GDPR Art. 17.3.b) | 9 |
| raw.payments | Payment dates, methods, amounts, `card_last4` | **KEEP** financial record / **ANONYMISE** `card_last4` (`NULL`) | Statutory accounting & tax obligation: 10 years (GDPR Art. 17.3.b); card digits stripped per data minimisation | 9 |
| raw.support_tickets | Free-text `subject`, `message`, `agent_notes` | **ANONYMISE / REDACT** (`[REDACTED - GDPR ART 17]`) | No legal obligation to retain; free text may contain IBAN/phone/address | 2 |
| raw.marketing_campaign_export | Email marketing export list | **DELETE** | Consent withdrawn & right to object (GDPR Art. 17.1 & Art. 21) | 1 |
| analytics.* / dbt DuckDB file | `analytics.customers`, `analytics.orders`, views (`v_marketing_audience`, `v_customers_masked`, `v_ds_churn_features`) & local DuckDB rebuild | **ANONYMISE** `analytics.customers` + trigger dbt full-refresh from cleaned `raw` layer | Derived analytical models must reflect source erasure | 2 customers / 9 orders |
| CSV files, exports, OpenRefine projects | Local `support_tickets.csv`, `support_tickets_redacted.csv`, `marketing_campaign_export.csv`, OpenRefine workspaces | **DELETE / RE-EXPORT** clean datasets from `raw` | Local copies outside DB must not retain erased PII | Local files |
| Backups and logs | PostgreSQL WAL/backups, application logs, `governance.erasure_log` | **KEEP** backups until rolling retention expiry (30 days) with restore-reapply procedure; **LOG** action without PII | Technical backup integrity; `governance.erasure_log` stores only `DSAR-2026-014` and row counts | N/A |

## 3. Execution (SQL file name, date, who)
* **SQL script:** `erase_10423.sql` (single atomic `BEGIN ... COMMIT` transaction)
* **Date & Time:** 2026-12-01
* **Executed by:** `shopfast_admin` (Custodian)
* **Audit trail:** Logged 5 entries in `governance.erasure_log` under reference `DSAR-2026-014` with **zero personal data** stored in the log table.

## 4. Verification (queries proving nothing is left, Presidio re-scan)
1. **Database verification queries:**
   * `SELECT * FROM raw.customers WHERE customer_id IN ('10423','11233');` → confirms `first_name='ERASED'`, `last_name='ERASED'`, `phone=NULL`, `address=NULL`, `birth_date=NULL`, `marketing_consent='false'`.
   * `SELECT COUNT(*) FROM raw.marketing_campaign_export WHERE LOWER(email)='camille.rousseau@orange.fr';` → returns `0`.
   * `SELECT subject, message, agent_notes FROM raw.support_tickets WHERE customer_id IN ('10423','11233');` → returns `[REDACTED - GDPR ART 17]` on both rows.
   * `SELECT * FROM governance.erasure_log WHERE request_ref = 'DSAR-2026-014';` → returns 5 audit rows with 0 PII.
2. **Microsoft Presidio re-scan:**
   * Re-running the tuned Presidio analyzer on the 2 rows of `support_tickets` (`10423`, `11233`) returns **0 PII entities detected** across both `message` and `agent_notes`.

## 5. Answer to the customer (5 lines: what was deleted, what is kept and why, until when)
Dear Camille Rousseau,
Following your erasure request (ref. DSAR-2026-014) under Article 17 of the GDPR, we have deleted or anonymised all personal profile data across both of your ShopFast accounts (IDs 10423 and 11233), removed your email from all marketing lists, and redacted your customer support tickets.
In accordance with our legal accounting and tax obligations (Article 17.3.b of the GDPR and Article L123-22 of the French Commercial Code), we are required to retain your invoice and payment records (9 orders) in restricted archives for **10 years** from the transaction date, after which they will be permanently deleted.
Your payment card digits (`card_last4`) and contact details have been stripped from these records, and no further promotional communications will be sent to you.