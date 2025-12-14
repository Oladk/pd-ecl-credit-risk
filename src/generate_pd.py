import numpy as np
import pandas as pd

np.random.seed(42)

N = 15000

df = pd.DataFrame({
    "loan_id": range(1, N + 1),
    "balance": np.round(np.random.exponential(2500, N), 2),
    "income": np.round(np.random.normal(1500, 600, N).clip(300), 2),
    "monthly_payment": np.round(np.random.normal(200, 80, N).clip(50), 2),
    "age": np.random.randint(18, 75, N),
    "term": np.random.choice([12, 24, 36, 48, 60], N, p=[0.1, 0.25, 0.3, 0.25, 0.1]),
    "arrears_3m": np.random.poisson(0.3, N)
})

df["dti"] = df["monthly_payment"] / df["income"]

logit_pd = (
    -3.2
    + 4.5 * df["dti"]
    + 0.015 * df["arrears_3m"]
    + 0.00025 * df["balance"]
    - 0.01 * df["age"]
)

pd_true = 1 / (1 + np.exp(-logit_pd))
df["default_12m"] = np.random.binomial(1, pd_true)

df.to_csv("data/pd_loans.csv", index=False)

print("Dataset généré dans data/pd_loans.csv")
