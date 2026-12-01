# Which governance guard was missing at ShopFast?

The missing guard was a **data contract**, enforced by a **test**: nobody had written down that `payments.amount` is in euros with 2 decimals. So when the payment team switched to cents, every value stayed "valid" (not null, unique, EUR, known method) and only range/distribution tests (amount ≤ 5000, median and mean between 50 and 500) catch it. Those tests now make the new batch fail while the history passes.
