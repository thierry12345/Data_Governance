"""CTP 2 - Exercise 1: profile customers.csv with pandas.
Run from ctp2/wassim:  python profile_customers.py
Goal: measure at least 8 rules and copy the numbers into quality_scorecard.csv
"""
import pandas as pd

df = pd.read_csv("../../shopfast-kit/data/customers.csv", dtype=str)   # dtype=str: keep the raw text (e.g. 01300)
n = len(df)
print("Rows:", n)
print(df.head())

# --- Completeness: how many empty values per column? ---
print("\nEmpty values per column:\n", df.isna().sum())

# --- Uniqueness: is customer_id unique? ---
print("\nDuplicated customer_id rows:", df["customer_id"].duplicated(keep=False).sum())

EMAIL_RE = r"^[^@\s]+@[^@\s]+\.[a-zA-Z]{2,}$"
rules = []  # (dimension, rule, failing_rows, total_rows)

def rule(dimension, name, failing, total):
    rules.append((dimension, name, int(failing), int(total)))

rule("Completeness", "email is filled", df["email"].isna().sum(), n)
rule("Uniqueness", "customer_id is unique", df["customer_id"].duplicated(keep=False).sum(), n)

# TODO 1 (Uniqueness): normalise email (strip + lower case) and count people registered twice
email = df.drop_duplicates()["email"].str.strip().str.lower().dropna()
rule("Uniqueness", "one account per person (lower-cased email)", email.duplicated(keep=False).sum(), len(email))

# TODO 2 (Validity): emails that do not match the regex
e = df["email"].dropna().str.strip()
rule("Validity", "email looks like an email", (~e.str.match(EMAIL_RE)).sum(), len(e))

# TODO 3 (Consistency): distinct values of country - how many spellings for 4 countries?
print("\nCountry spellings:", df["country"].nunique(), "\n", df["country"].value_counts(dropna=False))
c = df["country"].dropna()
rule("Consistency", "country is an ISO-2 code (FR DE ES BE)", (~c.isin(["FR", "DE", "ES", "BE"])).sum(), len(c))

# TODO 4 (Consistency): signup_date values NOT in the format YYYY-MM-DD
s = df["signup_date"].dropna()
rule("Consistency", "signup_date is YYYY-MM-DD", (~s.str.match(r"^\d{4}-\d{2}-\d{2}$")).sum(), len(s))

# TODO 5 (Validity): loyalty_tier values outside bronze / silver / gold / platinum
t = df["loyalty_tier"].dropna()
rule("Validity", "loyalty_tier in bronze/silver/gold/platinum", (~t.isin(["bronze", "silver", "gold", "platinum"])).sum(), len(t))

# TODO 6 (Accuracy): birth dates in the future or before 1906 (convert the ISO ones with pd.to_datetime)
dob = pd.to_datetime(df["birth_date"], format="%Y-%m-%d", errors="coerce").dropna()
rule("Accuracy", "birth_date between 1906 and today", ((dob < "1906-01-01") | (dob > pd.Timestamp.today())).sum(), len(dob))

# TODO 7 (Validity): French postal codes that do not have 5 digits
fr = df["country"].str.strip().str.lower().isin(["fr", "france", "fra"])
cp = df.loc[fr, "postal_code"].dropna()
rule("Validity", "French postal_code has 5 digits", (cp.str.len() != 5).sum(), len(cp))

# Bonus: score_pct = 100 * (1 - failing_rows / total_rows)
print("\n--- SCORECARD ---")
for dim, name, fail, tot in rules:
    print(f"{dim:<13} {name:<45} failing={fail:<5} total={tot:<5} score={100 * (1 - fail / tot):.2f}%")
