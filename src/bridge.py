"""Gross-margin bridge: forecast to actual, split into volume, mix, price, rebate and cost effects."""
import pandas as pd


def unit_margin(price, rebate, cost):
    return price * (1 - rebate) - cost


def bridge(df: pd.DataFrame) -> pd.Series:
    mf = unit_margin(df.price_fcst, df.rebate_fcst, df.cost_fcst)
    ma = unit_margin(df.price_act, df.rebate_act, df.cost_act)
    gm_f = (df.units_fcst * mf).sum()
    gm_a = (df.units_act * ma).sum()
    avg_mf = gm_f / df.units_fcst.sum()
    volume = (df.units_act.sum() - df.units_fcst.sum()) * avg_mf
    mix = (df.units_act * mf).sum() - df.units_act.sum() * avg_mf
    price = (df.units_act * (df.price_act - df.price_fcst) * (1 - df.rebate_fcst)).sum()
    rebate = (df.units_act * df.price_act * (df.rebate_fcst - df.rebate_act)).sum()
    cost = (df.units_act * (df.cost_fcst - df.cost_act)).sum()
    return pd.Series({"Forecast gross margin": gm_f, "Volume": volume, "Mix": mix, "Price": price,
                      "Rebates": rebate, "Unit cost": cost, "Actual gross margin": gm_a})


def bridge_by(df: pd.DataFrame, key: str) -> pd.DataFrame:
    return pd.DataFrame({k: bridge(g) for k, g in df.groupby(key)}).T


def revenue(df):
    nf = (df.units_fcst * df.price_fcst * (1 - df.rebate_fcst)).sum()
    na = (df.units_act * df.price_act * (1 - df.rebate_act)).sum()
    return nf, na
