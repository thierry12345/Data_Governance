-- CTP 4 - Exercise 4: GDPR Art. 17 Erasure for request DSAR-2026-014
-- Accounts handled: 10423 and duplicate 11233
-- Executed as shopfast_admin in a single atomic transaction

BEGIN;

-- 1. Create governance schema and audit log table if they do not exist (NO PII allowed)
CREATE SCHEMA IF NOT EXISTS governance;

CREATE TABLE IF NOT EXISTS governance.erasure_log (
    log_id          SERIAL PRIMARY KEY,
    request_ref     TEXT NOT NULL,
    executed_at     TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    executed_by     TEXT NOT NULL,
    target_table    TEXT NOT NULL,
    action_taken    TEXT NOT NULL,
    rows_affected   INTEGER NOT NULL,
    legal_basis     TEXT NOT NULL
);

-- 2. Anonymise customer profile in raw.customers (2 accounts: 10423, 11233)
UPDATE raw.customers
SET
    first_name        = 'ERASED',
    last_name         = 'ERASED',
    email             = 'erased_' || customer_id || '@anonymised.local',
    phone             = NULL,
    birth_date        = NULL,
    address           = NULL,
    city              = NULL,
    postal_code       = NULL,
    marketing_consent = 'false'
WHERE customer_id IN ('10423', '11233');

INSERT INTO governance.erasure_log (request_ref, executed_by, target_table, action_taken, rows_affected, legal_basis)
VALUES ('DSAR-2026-014', current_user, 'raw.customers', 'ANONYMISE_PROFILE', 2, 'GDPR Art. 17.1 - Right to erasure');

-- 3. Anonymise customer profile in analytics.customers (2 accounts: 10423, 11233)
UPDATE analytics.customers
SET
    first_name            = 'ERASED',
    last_name             = 'ERASED',
    email                 = 'erased_' || customer_id::text || '@anonymised.local',
    phone                 = NULL,
    has_marketing_consent = FALSE
WHERE customer_id IN (10423, 11233);

INSERT INTO governance.erasure_log (request_ref, executed_by, target_table, action_taken, rows_affected, legal_basis)
VALUES ('DSAR-2026-014', current_user, 'analytics.customers', 'ANONYMISE_PROFILE', 2, 'GDPR Art. 17.1 - Right to erasure');

-- 4. Redact free-text PII and delete/anonymise support tickets (2 rows)
UPDATE raw.support_tickets
SET
    subject     = '[REDACTED - GDPR ART 17]',
    message     = '[REDACTED - GDPR ART 17]',
    agent_notes = '[REDACTED - GDPR ART 17]'
WHERE customer_id IN ('10423', '11233');

INSERT INTO governance.erasure_log (request_ref, executed_by, target_table, action_taken, rows_affected, legal_basis)
VALUES ('DSAR-2026-014', current_user, 'raw.support_tickets', 'REDACT_FREETEXT', 2, 'GDPR Art. 17.1 - Right to erasure');

-- 5. Delete from marketing_campaign_export (1 row)
DELETE FROM raw.marketing_campaign_export
WHERE LOWER(TRIM(email)) = 'camille.rousseau@orange.fr'
   OR customer_id IN ('10423', '11233');

INSERT INTO governance.erasure_log (request_ref, executed_by, target_table, action_taken, rows_affected, legal_basis)
VALUES ('DSAR-2026-014', current_user, 'raw.marketing_campaign_export', 'DELETE', 1, 'GDPR Art. 17.1 & Art. 21 - Consent withdrawal');

-- 6. Retain orders and payments (9 rows each) for 10-year statutory accounting retention,
--    while stripping card_last4 in raw.payments (data minimisation)
UPDATE raw.payments
SET card_last4 = NULL
WHERE order_id IN (
    SELECT order_id FROM raw.orders WHERE customer_id IN ('10423', '11233')
);

INSERT INTO governance.erasure_log (request_ref, executed_by, target_table, action_taken, rows_affected, legal_basis)
VALUES ('DSAR-2026-014', current_user, 'raw.orders & raw.payments', 'RETAIN_INVOICES_STRIP_CARD', 9, 'GDPR Art. 17.3.b - French Commercial Code Art. L123-22 (10-year accounting retention)');

COMMIT;