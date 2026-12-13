"""Creates the synthetic (practice) raw data. Run once."""
import numpy as np, pandas as pd
rng = np.random.default_rng(42)
n_c, n_l = 3000, 5000
cities = ["Delhi", "Mumbai", "Bengaluru", "Pune", "Jaipur", "Lucknow"]
cust = pd.DataFrame({
    "customer_id": [f"C{i:05d}" for i in range(1, n_c + 1)],
    "age": rng.integers(21, 60, n_c),
    "city": rng.choice(cities, n_c, p=[.22, .22, .2, .14, .11, .11]),
    "employment_type": rng.choice(["Salaried", "Self-Employed", "Gig Worker"], n_c, p=[.6, .27, .13]),
    "monthly_income": rng.lognormal(10.75, .45, n_c).round(-2),
    "credit_score": np.clip(rng.normal(690, 70, n_c), 450, 880).round(),
})
loans = pd.DataFrame({
    "loan_id": [f"L{i:06d}" for i in range(1, n_l + 1)],
    "customer_id": rng.choice(cust.customer_id, n_l),
    "disbursal_date": pd.Timestamp("2024-01-01") + pd.to_timedelta(rng.integers(0, 730, n_l), "D"),
    "channel": rng.choice(["Mobile App", "Website", "DSA Agent", "Partner"], n_l, p=[.4, .25, .2, .15]),
    "loan_amount": rng.lognormal(11.5, .55, n_l).round(-3),
    "tenure_months": rng.choice([6, 12, 18, 24, 36], n_l, p=[.15, .3, .2, .25, .1]),
})
m = loans.merge(cust, on="customer_id", how="left")
loans["interest_rate"] = np.clip(20 - (m.credit_score - 690) / 25 + rng.normal(0, 1.5, n_l), 12, 30).round(2)
emi = m.loan_amount / m.tenure_months + m.loan_amount * loans.interest_rate / 1200
z = (-2.75 - (m.credit_score - 690) / 45 + 2.2 * (emi / m.monthly_income - .25)
     + .8 * (m.employment_type == "Gig Worker") + .3 * (m.employment_type == "Self-Employed")
     + .6 * (m.channel == "DSA Agent"))
loans["defaulted"] = (rng.random(n_l) < 1 / (1 + np.exp(-z))).astype(int)
# add real-world dirt so there is something to clean
cust.loc[rng.choice(n_c, 90, replace=False), "monthly_income"] = np.nan
i = rng.choice(n_c, 200, replace=False)
cust.loc[i, "city"] = cust.loc[i, "city"].str.upper() + " "
loans = pd.concat([loans, loans.sample(60, random_state=1)])
cust.to_csv("data/customers_raw.csv", index=False)
loans.to_csv("data/loans_raw.csv", index=False)
