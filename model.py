"""Claim frequency on 678,013 French motor insurance policies (Poisson GLM).

Question 1: do claim rates differ by area (A = rural ... F = dense urban)?
Question 2: does the bonus-malus score track real risk?

Usage: python model.py            # downloads the data from OpenML (id 41214)
"""
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

NUMERIC = ["ClaimNb", "Exposure", "VehPower", "VehAge", "DrivAge", "BonusMalus", "Density"]
TEXT = ["Area", "VehBrand", "VehGas", "Region"]
FORMULA = (
    "ClaimNb ~ C(Area, Treatment(reference='A')) + BonusMalus"
    " + DrivAge + VehAge + C(VehPower) + C(VehGas)"
)


def load() -> pd.DataFrame:
    from sklearn.datasets import fetch_openml

    return fetch_openml(data_id=41214, as_frame=True, parser="auto").frame


def prepare(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for col in NUMERIC:
        df[col] = pd.to_numeric(df[col].astype(str))
    for col in TEXT:
        df[col] = df[col].astype(str).str.strip().str.strip("'\"")
    df["Exposure"] = df["Exposure"].clip(upper=1)  # cap at one insured year
    return df


def fit(df: pd.DataFrame):
    # log(Exposure) is an offset, so coefficients describe claims per insured year.
    # HC0 robust standard errors allow for overdispersion.
    return smf.glm(
        FORMULA, data=df, family=sm.families.Poisson(), offset=np.log(df["Exposure"])
    ).fit(cov_type="HC0")


def summarize(model) -> tuple[pd.DataFrame, pd.Series]:
    est = pd.concat([model.params, model.conf_int()], axis=1)
    est.columns = ["estimate", "ci_low", "ci_high"]
    terms = [t for t in est.index if t.startswith("C(Area,")]
    area = np.exp(est.loc[terms])
    area.index = [t.split("[T.")[-1].rstrip("]") for t in terms]
    area.index.name = "area"
    bonus = 100 * np.expm1(10 * est.loc["BonusMalus"])  # % change per 10 points
    return area, bonus


if __name__ == "__main__":
    result = fit(prepare(load()))
    area, bonus = summarize(result)
    print(result.summary())
    print("\nClaims per year vs. Area A\n", area.round(3))
    print("\n% change in claims per 10 bonus-malus points\n", bonus.round(1))
    print("\nPearson chi2 / df:", round(result.pearson_chi2 / result.df_resid, 2))
    Path("results").mkdir(exist_ok=True)
    area.round(3).to_csv("results/area_rate_ratios.csv")
