# Chemical Supply Chain Control Tower

A fictional materials-planning demo for exploring how inventory cover and inbound delivery timing can affect a production plan. It provides a small delay scenario slider, material search and a transparent arrival-gap calculation.

This is an independent portfolio concept informed by public descriptions of integrated supply-chain data exchange. It is not affiliated with BASF, connected to an ERP or logistics provider, or based on real suppliers, demand or lead times.

## What it demonstrates

- A Flask application factory and read-only JSON endpoints.
- Synthetic inventory, daily demand, purchase-order and expected-arrival data.
- A transparent delay scenario from 0 to 30 days.
- Coverage and arrival-gap calculations, status filters and search.
- Input validation and tests for scenario behavior and edge cases.

The scenario is a planning aid, not a purchase-order recommendation. Real planning requires authorized ERP data, units and calendars, supplier confirmation, safety-stock policy, production priorities and planner review.

## Run locally

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -q
python app.py
```

Open http://127.0.0.1:5006. No external data or credentials are required.

## API

- `GET /api/health`
- `GET /api/overview?delay_days=5`
- `GET /api/materials?delay_days=5&status=At%20risk&q=solvent`
- `GET /api/materials/MAT-027?delay_days=5`

## Calculation

`coverage_days = on_hand / average_daily_demand`

`arrival_gap_days = max(0, expected_arrival_days + scenario_delay_days - coverage_days)`

`arrival_gap_units = arrival_gap_days × average_daily_demand`

These are deliberately simple demo calculations; they omit replenishment policies, calendars, reservations, quality holds, transport uncertainty and multi-echelon inventory.
