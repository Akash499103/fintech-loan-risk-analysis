"""Clean -> feature engineering -> SQL -> risk model -> policy test.
Run from the project folder:  python python/analysis.py"""
import sqlite3, re
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler

# 1. Load
cust = pd.read_csv("data/customers_raw.csv")
loans = pd.read_csv("data/loans_raw.csv")

# 2. Clean
before = len(loans)
loans = loans.drop_duplicates("loan_id")
print("Duplicate loans removed:", before - len(loans))
cust["city"] = cust.city.str.strip().str.title()
print("Missing incomes filled:", cust.monthly_income.isna().sum())
cust["monthly_income"] = cust.monthly_income.fillna(
    cust.groupby("employment_type").monthly_income.transform("median"))

# 3. Join and create new columns
df = loans.merge(cust, on="customer_id", how="left")
df["emi"] = df.loan_amount/df.tenure_months + df.loan_amount*df.interest_rate/1200
df["emi_to_income"] = df.emi / df.monthly_income
df["score_band"] = pd.cut(df.credit_score, [0, 600, 650, 700, 750, 900], right=False,
                          labels=["1. Below 600", "2. 600-649", "3. 650-699", "4. 700-749", "5. 750+"]).astype(str)
# Simplified profit: average outstanding is about 55% of the loan
base = df.loan_amount * 0.55 * df.tenure_months / 12
df["interest_income"] = base * df.interest_rate/100 * np.where(df.defaulted == 1, 0.3, 1)
df["funding_cost"] = base * 0.09
df["credit_loss"] = df.defaulted * df.loan_amount * 0.65
df["net_profit"] = df.interest_income - df.funding_cost - df.credit_loss
df = df.round(2)
df.to_csv("output/loan_master.csv", index=False)

# 4. Run every SQL query
con = sqlite3.connect("output/fintech.db")
df.to_sql("loan_master", con, if_exists="replace", index=False)
for block in open("sql/queries.sql").read().split("-- name: ")[1:]:
    name, query = block.split("\n", 1)
    result = pd.read_sql(query, con)
    result.to_csv(f"output/{name}.csv", index=False)
    print("\n==", name, "==\n", result.head(8).to_string(index=False))

# 5. Default risk model (same customer never in both train and test)
X = pd.get_dummies(df[["credit_score", "emi_to_income", "age", "employment_type", "channel"]], drop_first=True).astype(float)
y = df.defaulted
tr, te = next(GroupShuffleSplit(1, test_size=0.3, random_state=7).split(X, y, df.customer_id))
sc = StandardScaler().fit(X.iloc[tr])
model = LogisticRegression().fit(sc.transform(X.iloc[tr]), y.iloc[tr])
prob = model.predict_proba(sc.transform(X.iloc[te]))[:, 1]
print("\nModel ROC AUC:", round(roc_auc_score(y.iloc[te], prob), 3))
print(pd.Series(model.coef_[0], index=X.columns).sort_values().round(2))

# 6. Policy test: what if we reject low credit scores?
rows = []
for cut in [0, 550, 575, 600, 625, 650, 675, 700]:
    k = df[df.credit_score >= cut]
    rows.append([cut, round(100*len(k)/len(df), 1), round(100*k.defaulted.mean(), 2), round(k.net_profit.sum()/1e5, 1)])
pol = pd.DataFrame(rows, columns=["min_score", "approval_pct", "default_rate_pct", "net_profit_lakh"])
pol.to_csv("output/policy_test.csv", index=False)
print("\n", pol.to_string(index=False))
