{% docs gross_revenue %}
**Gross revenue (EUR)** — total amount paid by the customer for an order, VAT included, shipping included, before refunds.
Owner: Head of Sales · Steward: Karim Benali · Status: approved (2026-11-10)
{% enddocs %}

{% docs net_revenue %}
**Net revenue (EUR)** — what ShopFast really earns on an order: gross revenue minus refunds, **excluding VAT**, shipping fees included.
Formula: `(total_amount_eur - refunded_eur) / 1.20`, rounded to 2 decimals.
Example: €120 paid, no refund → €100.00; €120 paid, €24 refunded → €80.00.
Owner: Paul Girard (Head of Finance) · Steward: Karim Benali · Status: approved (2026-11-25)
Sales commissions (VAT included) use **gross revenue minus refunds**, not this term.
{% enddocs %}

{% docs active_customer %}
**Active customer** — a customer account with at least one **non-cancelled** order in the **last 12 months**.
Rule: `last non-cancelled order_date >= current_date - interval 12 months`.
Example: last non-cancelled order on 2026-03-01 → active on 2026-11-25; only a cancelled order in 2026 → not active.
Owner: Paul Girard (Head of Finance) · Steward: Karim Benali · Status: approved (2026-11-25)
Sales' 6-month view is a separate term: *recently active customer*.
{% enddocs %}

{% docs recently_active_customer %}
**Recently active customer (6 months)** — a customer account with at least one non-cancelled order in the last 6 months. Used by the Sales dashboard and marketing campaigns.
Owner: Sara Martin (Head of Sales) · Steward: Karim Benali · Status: approved (2026-11-25)
{% enddocs %}

{% docs churned_customer %}
**Churned customer** — a customer account that has placed at least one non-cancelled order in the past but none in the last 12 months (i.e. a customer that is no longer an active customer).
Example: last order on 2025-06-10 → churned on 2026-11-25.
Owner: Sara Martin (Head of Sales) · Steward: Karim Benali · Status: approved (2026-11-25)
{% enddocs %}

{% docs customer %}
**Customer** — a customer account (`customer_id`) created on the ShopFast website or app. One person may own several accounts; accounts are not merged.
Owner: Sara Martin (Head of Sales) · Steward: Karim Benali · Status: approved (2026-11-25)
{% enddocs %}

{% docs order %}
**Order** — one purchase checked out by a customer (`order_id`), whatever its status (including cancelled and returned). Contains one or more order lines.
Owner: Sara Martin (Head of Sales) · Steward: Karim Benali · Status: approved (2026-11-25)
{% enddocs %}
