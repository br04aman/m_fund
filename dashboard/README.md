# dashboard/

`bluestock_mf_dashboard.html` — a single, self-contained, interactive
dashboard built with Plotly. No server or install is required.

## Open it

Double-click the file, or open it in any modern browser:

```
dashboard/bluestock_mf_dashboard.html
```

## Pages

| Page | Contents |
|---|---|
| 1. Industry Overview | KPI cards, industry AUM trend, AUM by fund house |
| 2. Fund Performance | Risk-return bubble map, fund scorecard table, fund vs benchmark |
| 3. Investor Analytics | Flows by state, transaction mix, SIP by age, monthly volume |
| 4. SIP & Market Trends | SIP inflow vs NIFTY 50, category heat-map, top categories |

Each page supports hover tooltips; switch pages using the tab bar.

## Rebuild

```bash
python scripts/build_dashboard.py       # regenerate the HTML
python scripts/capture_dashboard.py     # PNG screenshots -> reports/charts/
```

> Power BI / Tableau are GUI tools that cannot be scripted headlessly, so this
> Plotly HTML dashboard is the scriptable equivalent used as the deliverable.
