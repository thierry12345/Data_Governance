# Impact note: `payments.amount` switches from euros to cents

Command: `dbt ls --select source:shopfast_raw.payments+`. Downstream: `stg_payments` → `fct_orders` → `dim_customers` → **Sales dashboard**, **Finance monthly revenue report**, **Churn-prediction ML model**.

1. **What breaks:** `refunded_eur` becomes 100× too large, so `net_revenue_eur` (fct_orders) and `lifetime_net_revenue_eur` (dim_customers) go wrong and can even turn negative. Every revenue figure in the 3 exposures is wrong.
2. **Owners to warn:** Sara Martin (Sales dashboard, fct_orders, dim_customers), Paul Girard (Finance report, stg_payments) and Karim Benali (steward, churn model).
3. **Fix:** in `stg_payments`, convert the source value (`amount / 100.0`) so `amount` stays **EUR with 2 decimals** as documented. Any other new unit gets a new column name (for example `amount_cents`).
4. **Test to add:** `refunded_eur <= gross_revenue_eur` on fct_orders (`dbt_utils.expression_is_true`), and a range test on `stg_payments.amount` (for example between 0 and 10,000 EUR) so a ×100 jump fails the build.
5. **Who approves:** Paul Girard (Head of Finance), owner of `stg_payments` and of the *net revenue* term, before the payments team deploys. The change goes through a pull request reviewed by the steward.
