"""CTP 4 - Exercise 3 STARTER: pseudonymisation is not anonymisation.
Part A: an UNSALTED hash of an email can be reversed by anyone who has a list of emails.
Part B: k-anonymity of a 'harmless' export (postal code + birth year + tier).
"""
import hashlib, hmac
import pandas as pd

c = pd.read_csv("../shopfast-kit/data/customers.csv", dtype=str).drop_duplicates()
c["email"] = c["email"].str.strip().str.lower()
c = c[c["email"].notna()]

# ---------- Part A ----------
c["email_sha256"] = c["email"].map(lambda e: hashlib.sha256(e.encode()).hexdigest())          # what a junior engineer ships
# TODO A1: create c["email_hmac"] with hmac.new(SECRET, email, hashlib.sha256) - SECRET is a key kept outside Git
SECRET = b"shopfast-hmac-secret-key-2026"
c["email_hmac"] = c["email"].map(lambda e: hmac.new(SECRET, e.encode(), hashlib.sha256).hexdigest())
leaked = pd.read_csv("../shopfast-kit/data/marketing_campaign_export.csv", dtype=str)  # attacker has a list of emails
lookup = {hashlib.sha256(e.strip().lower().encode()).hexdigest(): e for e in leaked["email"].dropna()}
reid_plain = c["email_sha256"].map(lookup).notna().sum()
print(f"Part A - re-identified with a list of {len(lookup)} emails: plain SHA-256 = {reid_plain}")
# TODO A2: try the same attack on email_hmac. How many people can the attacker re-identify now? Why?
attacker_lookup = {hmac.new(b"unknown-key", e.strip().lower().encode(), hashlib.sha256).hexdigest(): e for e in leaked["email"].dropna()}
reid_hmac = c["email_hmac"].map(attacker_lookup).notna().sum()
print(f"Part A (TODO A2) - re-identified with HMAC (without secret key): {reid_hmac} (0 because HMAC requires the secret key)")
# ---------- Part B ----------
import re
c["birth_year"] = c["birth_date"].map(lambda v: int(re.search(r"(\d{4})", str(v)).group(1)) if re.search(r"(\d{4})", str(v)) else None)
qi = ["postal_code", "birth_year", "loyalty_tier"]          # quasi-identifiers of a 'harmless' export
k = c.groupby(qi)["customer_id"].transform("count")       # k = size of the group each row belongs to
print(f"Part B - {int((k == 1).sum())} of {len(c)} rows are unique (k=1) on {qi}")
# TODO B1: generalise - postal code -> 2-digit department, birth year -> decade. Recompute k. Enough?
c["department"] = c["postal_code"].fillna("").str.strip().str[:2]
c["birth_decade"] = (c["birth_year"] // 10) * 10
qi_b1 = ["department", "birth_decade", "loyalty_tier"]
k_b1 = c.groupby(qi_b1, dropna=False)["customer_id"].transform("count")
print(f"TODO B1 - {int((k_b1 == 1).sum())} unique (k=1) and {int((k_b1 < 5).sum())} rows with k < 5 on {qi_b1}")
# TODO B2: generalise more (country instead of department) until k >= 5 for most rows
qi_b2 = ["country", "birth_decade", "loyalty_tier"]
k_b2 = c.groupby(qi_b2, dropna=False)["customer_id"].transform("count")
print(f"TODO B2 - {int((k_b2 == 1).sum())} unique (k=1) and {int((k_b2 < 5).sum())} rows with k < 5 on {qi_b2}")
# TODO B3: suppress (remove) the remaining rows with k < 5. How many rows did you lose? Is the export still useful?
c_anon = c[k_b2 >= 5].copy()
lost_rows = len(c) - len(c_anon)
print(f"TODO B3 - Lost {lost_rows} rows ({lost_rows / len(c) * 100:.1f}%), remaining k-anonymous rows (k >= 5): {len(c_anon)}")