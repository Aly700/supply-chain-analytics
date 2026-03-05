from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path
import random

import pandas as pd


SEED = 42
RANDOM = random.Random(SEED)

PART_CATEGORIES = {
    "Structures": {"qty_min": 5, "qty_max": 70, "base_cost": 1450.0},
    "Avionics": {"qty_min": 2, "qty_max": 40, "base_cost": 3200.0},
    "Interiors": {"qty_min": 10, "qty_max": 140, "base_cost": 420.0},
    "Electrical": {"qty_min": 20, "qty_max": 260, "base_cost": 135.0},
    "Fasteners": {"qty_min": 120, "qty_max": 1000, "base_cost": 7.5},
}

SUPPLIERS = [
    {"name": "AeroStruct Canada", "region": "Canada", "late_bias": -0.3, "cost_mult": 1.02, "defect_rate": 0.014},
    {"name": "Maple Forge", "region": "Canada", "late_bias": 0.2, "cost_mult": 0.95, "defect_rate": 0.014},
    {"name": "GreatLakes Dynamics", "region": "US", "late_bias": 0.4, "cost_mult": 1.00, "defect_rate": 0.018},
    {"name": "BlueSky Components", "region": "US", "late_bias": -0.1, "cost_mult": 1.08, "defect_rate": 0.013},
    {"name": "EuroWing Metals", "region": "EU", "late_bias": 0.7, "cost_mult": 1.10, "defect_rate": 0.022},
    {"name": "Nordic Avio", "region": "EU", "late_bias": 0.1, "cost_mult": 1.04, "defect_rate": 0.015},
    {"name": "Pacific Circuits", "region": "Asia", "late_bias": 1.8, "cost_mult": 0.92, "defect_rate": 0.032},
    {"name": "Tiger Industrial", "region": "Asia", "late_bias": 0.9, "cost_mult": 0.90, "defect_rate": 0.024},
    {"name": "NovaWing Systems", "region": "EU", "late_bias": 2.3, "cost_mult": 1.12, "defect_rate": 0.028},
    {"name": "Summit FastenTech", "region": "US", "late_bias": 0.0, "cost_mult": 0.88, "defect_rate": 0.012},
]

BAD_SUPPLIERS = {"Pacific Circuits", "NovaWing Systems"}
EXCELLENT_SUPPLIER = "AeroStruct Canada"


def random_date(start: date, end: date) -> date:
    days = (end - start).days
    return start + timedelta(days=RANDOM.randint(0, days))


def build_dataset() -> pd.DataFrame:
    rows = []
    row_count = RANDOM.randint(300, 600)
    start_date = date(2025, 1, 1)
    end_date = date(2025, 12, 31)
    category_names = list(PART_CATEGORIES.keys())

    for idx in range(1, row_count + 1):
        supplier = RANDOM.choice(SUPPLIERS)
        category = RANDOM.choices(category_names, weights=[23, 17, 20, 24, 16], k=1)[0]
        category_cfg = PART_CATEGORIES[category]

        expedited = RANDOM.random() < 0.16
        requested_date = random_date(start_date, end_date)

        promised_lead_days = RANDOM.randint(6, 36)
        if expedited:
            promised_lead_days = max(2, promised_lead_days - RANDOM.randint(2, 8))
        promised_date = requested_date + timedelta(days=promised_lead_days)

        # Base lateness draw relative to promised date:
        # 70% early/on-time, 15% slight late, 10% late, 5% very late.
        lateness_roll = RANDOM.random()
        if lateness_roll < 0.70:
            promised_slack_days = RANDOM.randint(-2, 0)
        elif lateness_roll < 0.85:
            promised_slack_days = RANDOM.randint(1, 2)
        elif lateness_roll < 0.95:
            promised_slack_days = RANDOM.randint(3, 5)
        else:
            promised_slack_days = RANDOM.randint(6, 10)

        # Conservative planning buffers make the network trend earlier than promised.
        promised_slack_days -= 2

        supplier_name = supplier["name"]
        if supplier_name in BAD_SUPPLIERS:
            promised_slack_days += 2
        elif supplier_name == EXCELLENT_SUPPLIER:
            promised_slack_days -= 1

        if expedited:
            promised_slack_days -= 1

        promised_slack_days = max(-5, min(12, promised_slack_days))
        delivered_date = promised_date + timedelta(days=promised_slack_days)

        quantity = RANDOM.randint(category_cfg["qty_min"], category_cfg["qty_max"])
        unit_cost = category_cfg["base_cost"] * supplier["cost_mult"] * RANDOM.uniform(0.87, 1.24)
        if expedited:
            unit_cost *= RANDOM.uniform(1.20, 1.45)
        unit_cost = round(unit_cost, 2)

        defect_rate = supplier["defect_rate"]
        if expedited:
            defect_rate += 0.001
        defect_flag = RANDOM.random() < defect_rate

        rows.append(
            {
                "DeliveryID": f"D{idx:04d}",
                "Supplier": supplier["name"],
                "PartCategory": category,
                "SupplierRegion": supplier["region"],
                "RequestedDate": requested_date.isoformat(),
                "PromisedDate": promised_date.isoformat(),
                "DeliveredDate": delivered_date.isoformat(),
                "Quantity": quantity,
                "UnitCost": unit_cost,
                "Expedited": expedited,
                "DefectFlag": defect_flag,
            }
        )

    return pd.DataFrame(rows)


def main() -> None:
    output_path = Path(__file__).resolve().parents[1] / "data" / "supplier_deliveries.csv"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    dataset = build_dataset()
    dataset.to_csv(output_path, index=False)

    print(f"Rows written: {len(dataset)} | Output: {output_path}")


if __name__ == "__main__":
    main()
