# Supply Chain Analytics Tool

This project simulates supplier delivery performance and produces an executive KPI report with charts for supplier monitoring and continuous improvement.

It is designed as a resume-ready analytics artifact for logistics and manufacturing roles, with a focus on:
- delivery reliability
- supplier risk tracking
- defect and quality performance
- expedited shipping cost impact

## Use Case (Aerospace Manufacturing / Logistics)

In aerospace supply chains, late or low-quality inbound parts can disrupt production schedules and increase program cost.  
This tool helps operations and procurement teams quickly identify:
- which suppliers are driving schedule risk
- which part categories are bottlenecks
- how expedited shipments affect spend
- where quality issues are concentrated

## Quickstart

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/generate_supply_chain_data.py && python src/supply_chain_report.py
```

## Outputs Generated

- Synthetic dataset: `data/supplier_deliveries.csv`
- Executive report: `outputs/reports/supply_chain_summary.md`
- Charts:
  - `outputs/charts/on_time_rate_by_supplier.png`
  - `outputs/charts/avg_lateness_by_supplier.png`
  - `outputs/charts/late_rate_by_category.png`
  - `outputs/charts/expedited_rate_over_time.png`
  - `outputs/charts/defects_by_supplier.png`

## Chart Preview

### On-Time Rate by Supplier
![On-Time Rate by Supplier](outputs/charts/on_time_rate_by_supplier.png)

### Average Lateness by Supplier (Late-Only)
![Average Lateness by Supplier](outputs/charts/avg_lateness_by_supplier.png)

### Late Rate by Category
![Late Rate by Category](outputs/charts/late_rate_by_category.png)

### Expedited Rate Over Time
![Expedited Rate Over Time](outputs/charts/expedited_rate_over_time.png)

### Defects by Supplier
![Defects by Supplier](outputs/charts/defects_by_supplier.png)
