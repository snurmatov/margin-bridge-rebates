import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from data import build
from bridge import bridge, bridge_by


def test_bridge_reconciles_exactly():
    b = bridge(build())
    steps = b[["Volume", "Mix", "Price", "Rebates", "Unit cost"]].sum()
    assert abs(b["Forecast gross margin"] + steps - b["Actual gross margin"]) < 1e-6


def test_each_channel_reconciles():
    for _, r in bridge_by(build(), "channel").iterrows():
        assert abs(r.iloc[0] + r.iloc[1:6].sum() - r.iloc[6]) < 1e-6


def test_rebate_tier_cross_only_hits_dach():
    by = bridge_by(build(), "channel")
    assert by.loc["DACH distributors", "Rebates"] < 0
    for ch in by.index.drop("DACH distributors"):
        assert abs(by.loc[ch, "Rebates"]) < 1e-6


def test_no_change_means_no_variance():
    df = build()
    for c in ["units", "price", "rebate", "cost"]:
        df[f"{c}_act"] = df[f"{c}_fcst"]
    b = bridge(df)
    assert abs(b[["Volume", "Mix", "Price", "Rebates", "Unit cost"]]).max() < 1e-6
