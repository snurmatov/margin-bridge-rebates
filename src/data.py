"""Synthetic Q3 2026 forecast and actual data for a fictional EMEA test-equipment distributor."""
import numpy as np
import pandas as pd

PRODUCTS = {
    # family: (list price EUR, unit cost EUR)
    "Digital multimeters": (420.0, 190.0),
    "Clamp meters": (310.0, 150.0),
    "Thermal cameras": (2600.0, 1350.0),
    "Insulation testers": (1450.0, 700.0),
    "Calibration services": (380.0, 120.0),
}
CHANNELS = ["DACH distributors", "France distributors", "Benelux distributors", "MEA distributors"]

# Forecast rebate rates by channel (year-end volume rebate, % of net invoice)
REBATE_FCST = {"DACH distributors": 0.04, "France distributors": 0.035,
               "Benelux distributors": 0.03, "MEA distributors": 0.025}


def build(seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = []
    for ch in CHANNELS:
        for fam, (price, cost) in PRODUCTS.items():
            base = {"Digital multimeters": 3200, "Clamp meters": 2600, "Thermal cameras": 380,
                    "Insulation testers": 520, "Calibration services": 1500}[fam]
            scale = {"DACH distributors": 1.4, "France distributors": 1.0,
                     "Benelux distributors": 0.7, "MEA distributors": 0.6}[ch]
            uf = round(base * scale * rng.uniform(0.9, 1.1))
            pf = round(price * rng.uniform(0.94, 1.0), 2)
            cf = round(cost * rng.uniform(0.97, 1.03), 2)
            rows.append(dict(channel=ch, family=fam, units_fcst=uf, price_fcst=pf,
                             rebate_fcst=REBATE_FCST[ch], cost_fcst=cf))
    df = pd.DataFrame(rows)

    # Actual quarter: the story behind the variance
    df["units_act"] = df["units_fcst"]
    df["price_act"] = df["price_fcst"]
    df["rebate_act"] = df["rebate_fcst"]
    df["cost_act"] = df["cost_fcst"]
    # 1) Entry multimeters and clamp meters sell above forecast (volume up, mix down)
    m = df["family"].isin(["Digital multimeters", "Clamp meters"])
    df.loc[m, "units_act"] = (df.loc[m, "units_fcst"] * 1.14).round()
    # 2) Thermal cameras miss forecast in DACH and France
    m = (df["family"] == "Thermal cameras") & df["channel"].isin(["DACH distributors", "France distributors"])
    df.loc[m, "units_act"] = (df.loc[m, "units_fcst"] * 0.82).round()
    # 3) A 3% list-price increase from 1 August lands on two-thirds of the quarter
    df["price_act"] = (df["price_fcst"] * 1.02).round(2)
    # 4) The DACH distributor crosses the next rebate tier: 4% -> 6% on the whole year to date
    df.loc[df["channel"] == "DACH distributors", "rebate_act"] = 0.06
    # 5) Calibration services grow in Benelux (new lab capacity)
    m = (df["family"] == "Calibration services") & (df["channel"] == "Benelux distributors")
    df.loc[m, "units_act"] = (df.loc[m, "units_fcst"] * 1.30).round()
    # 6) Component cost inflation on thermal cameras
    m = df["family"] == "Thermal cameras"
    df.loc[m, "cost_act"] = (df.loc[m, "cost_fcst"] * 1.04).round(2)
    df["units_act"] = df["units_act"].astype(int)
    return df
