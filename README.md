# Gross margin bridge: forecast to actual, with rebates

A quarterly gross-margin bridge for a fictional EMEA test-equipment distributor business (synthetic data). It explains why Q3 2026 gross margin differed from the forecast, split into volume, mix, price, rebate and unit-cost effects, by channel and by product family.

![Waterfall](output/margin_bridge_waterfall.png)

## The story in the numbers
- Gross margin beat forecast by €0.58m (€7.77m to €8.35m).
- Volume (+€0.82m) and an August list-price increase (+€0.32m) drove the beat.
- Underneath, €0.56m of margin eroded: a mix shift towards entry-level meters (−€0.37m), the DACH distributor crossing its 6% rebate tier (−€0.12m) and cost inflation on thermal cameras (−€0.06m).
- The one-page memo ([PDF](output/margin_bridge_Q3_2026.pdf)) ends with three actions for the next outlook.

## Method
For each channel and product line, unit margin = net price × (1 − rebate rate) − unit cost.

| Effect | Formula |
|---|---|
| Volume | (actual units − forecast units) × forecast average unit margin |
| Mix | Σ actual units × forecast unit margin − actual units × forecast average unit margin |
| Price | Σ actual units × (actual price − forecast price) × (1 − forecast rebate rate) |
| Rebates | Σ actual units × actual price × (forecast rebate rate − actual rebate rate) |
| Unit cost | Σ actual units × (forecast cost − actual cost) |

The five effects add up exactly to the difference between actual and forecast gross margin. The tests check this for the total and for every channel.

## Files
- `src/data.py`: builds the synthetic forecast and actual data (seed 7): 4 distributor channels × 5 product families.
- `src/bridge.py`: the bridge calculation.
- `src/report.py`: writes the Excel workbook, the waterfall chart and the PDF memo.
- `output/margin_bridge_Q3_2026.xlsx`: the same bridge with live Excel formulas (SUMPRODUCT on the Inputs sheet) and a check row that must equal zero.
- `tests/test_bridge.py`: 4 pytest tests (exact reconciliation, per-channel reconciliation, the rebate effect hits only DACH, zero variance when nothing changes).

## Run
```bash
pip install pandas numpy matplotlib openpyxl pytest
cd src && python report.py
cd .. && pytest -q
```

## Limits
- Synthetic data; no FX, freight or bookings-to-shipments timing.
- Rebates are a single year-end rate per channel; a real model would accrue tiered rebates monthly and true them up at year end.
