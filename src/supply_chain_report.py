from __future__ import annotations

from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def pct(value: float) -> str:
    return f"{value * 100:.1f}%"


def money(value: float) -> str:
    return f"${value:,.2f}"


def normalize_minmax(series: pd.Series) -> pd.Series:
    series_min = series.min()
    series_max = series.max()
    if series_max == series_min:
        return pd.Series(0.0, index=series.index)
    return (series - series_min) / (series_max - series_min)


def build_supplier_summary(df: pd.DataFrame) -> pd.DataFrame:
    grouped = df.groupby("Supplier", as_index=False).agg(
        Deliveries=("DeliveryID", "count"),
        OnTimeRate=("OnTimeFlag", "mean"),
        DefectRate=("DefectFlag", "mean"),
    )
    grouped["LateRate"] = 1 - grouped["OnTimeRate"]

    late_only = (
        df[df["PromisedSlackDays"] > 0]
        .groupby("Supplier", as_index=False)
        .agg(AvgLatenessLateOnly=("PromisedSlackDays", "mean"))
    )

    summary = grouped.merge(late_only, on="Supplier", how="left")
    summary["AvgLatenessLateOnly"] = summary["AvgLatenessLateOnly"].fillna(0.0)

    late_norm = normalize_minmax(summary["LateRate"])
    avg_late_norm = normalize_minmax(summary["AvgLatenessLateOnly"])
    defect_norm = normalize_minmax(summary["DefectRate"])
    summary["RiskScore"] = 100 * (
        (0.50 * late_norm) + (0.30 * avg_late_norm) + (0.20 * defect_norm)
    )

    return summary.sort_values("RiskScore", ascending=False).reset_index(drop=True)


def save_charts(df: pd.DataFrame, supplier_summary: pd.DataFrame, charts_dir: Path) -> None:
    charts_dir.mkdir(parents=True, exist_ok=True)
    plt.style.use("ggplot")

    on_time_chart = supplier_summary.sort_values("OnTimeRate")
    plt.figure(figsize=(11, 6))
    plt.bar(on_time_chart["Supplier"], on_time_chart["OnTimeRate"] * 100, color="#2f6fa3")
    plt.title("On-Time Delivery Rate by Supplier")
    plt.ylabel("On-Time Rate (%)")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(charts_dir / "on_time_rate_by_supplier.png", dpi=140)
    plt.close()

    late_chart = supplier_summary.sort_values("AvgLatenessLateOnly", ascending=False)
    plt.figure(figsize=(11, 6))
    plt.bar(late_chart["Supplier"], late_chart["AvgLatenessLateOnly"], color="#c75146")
    plt.title("Average Lateness by Supplier (Late Deliveries Only)")
    plt.ylabel("Average Lateness (days)")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(charts_dir / "avg_lateness_by_supplier.png", dpi=140)
    plt.close()

    category_late = (
        df.groupby("PartCategory", as_index=False)
        .agg(LateRate=("OnTimeFlag", lambda x: 1 - x.mean()))
        .sort_values("LateRate", ascending=False)
    )
    plt.figure(figsize=(9, 5))
    plt.bar(category_late["PartCategory"], category_late["LateRate"] * 100, color="#de8f05")
    plt.title("Late Delivery Rate by Part Category")
    plt.ylabel("Late Rate (%)")
    plt.xticks(rotation=20, ha="right")
    plt.tight_layout()
    plt.savefig(charts_dir / "late_rate_by_category.png", dpi=140)
    plt.close()

    monthly_expedited = (
        df.assign(DeliveredMonth=df["DeliveredDate"].dt.to_period("M").dt.to_timestamp())
        .groupby("DeliveredMonth", as_index=False)
        .agg(ExpeditedRate=("Expedited", "mean"))
        .sort_values("DeliveredMonth")
    )
    month_labels = monthly_expedited["DeliveredMonth"].dt.strftime("%Y-%m").tolist()
    expedited_rates = (monthly_expedited["ExpeditedRate"] * 100).tolist()
    plt.figure(figsize=(10, 5))
    plt.plot(
        month_labels,
        expedited_rates,
        marker="o",
        linewidth=2,
        color="#4c956c",
    )
    plt.title("Expedited Shipment Rate Over Time (Monthly)")
    plt.ylabel("Expedited Rate (%)")
    plt.xlabel("Month")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(charts_dir / "expedited_rate_over_time.png", dpi=140)
    plt.close()

    defects_chart = supplier_summary.sort_values("DefectRate", ascending=False)
    plt.figure(figsize=(11, 6))
    plt.bar(defects_chart["Supplier"], defects_chart["DefectRate"] * 100, color="#7d4e57")
    plt.title("Defect Rate by Supplier")
    plt.ylabel("Defect Rate (%)")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(charts_dir / "defects_by_supplier.png", dpi=140)
    plt.close()


def supplier_table_markdown(summary: pd.DataFrame) -> str:
    top10 = summary.head(10)
    header = (
        "| Supplier | Deliveries | On-Time Rate | Late Rate | Avg Lateness (Late-Only Days) | "
        "Defect Rate | Risk Score |\n"
        "|---|---:|---:|---:|---:|---:|---:|"
    )
    rows = []
    for _, row in top10.iterrows():
        rows.append(
            "| {supplier} | {deliveries} | {on_time} | {late_rate} | {avg_late:.2f} | {defect} | {risk:.1f} |".format(
                supplier=row["Supplier"],
                deliveries=int(row["Deliveries"]),
                on_time=pct(row["OnTimeRate"]),
                late_rate=pct(row["LateRate"]),
                avg_late=row["AvgLatenessLateOnly"],
                defect=pct(row["DefectRate"]),
                risk=row["RiskScore"],
            )
        )
    return "\n".join([header] + rows)


def category_table_markdown(df: pd.DataFrame) -> str:
    category_summary = (
        df.groupby("PartCategory", as_index=False)
        .agg(Deliveries=("DeliveryID", "count"), LateRate=("OnTimeFlag", lambda x: 1 - x.mean()))
        .sort_values("LateRate", ascending=False)
    )
    header = "| PartCategory | Deliveries | Late Rate |\n|---|---:|---:|"
    rows = []
    for _, row in category_summary.iterrows():
        rows.append(
            "| {category} | {deliveries} | {late_rate} |".format(
                category=row["PartCategory"],
                deliveries=int(row["Deliveries"]),
                late_rate=pct(row["LateRate"]),
            )
        )
    return "\n".join([header] + rows)


def top_late_deliveries_markdown(df: pd.DataFrame) -> str:
    late_deliveries = (
        df[df["PromisedSlackDays"] > 0]
        .sort_values("PromisedSlackDays", ascending=False)
        .head(10)
        .copy()
    )
    header = (
        "| DeliveryID | Supplier | PartCategory | PromisedDate | DeliveredDate | LateDays | Expedited |\n"
        "|---|---|---|---|---|---:|---|"
    )
    if late_deliveries.empty:
        return "\n".join([header, "| _None_ | _None_ | _None_ | _None_ | _None_ | 0 | False |"])

    rows = []
    for _, row in late_deliveries.iterrows():
        rows.append(
            "| {delivery_id} | {supplier} | {category} | {promised_date} | {delivered_date} | {late_days} | {expedited} |".format(
                delivery_id=row["DeliveryID"],
                supplier=row["Supplier"],
                category=row["PartCategory"],
                promised_date=row["PromisedDate"].strftime("%Y-%m-%d"),
                delivered_date=row["DeliveredDate"].strftime("%Y-%m-%d"),
                late_days=int(row["PromisedSlackDays"]),
                expedited=bool(row["Expedited"]),
            )
        )
    return "\n".join([header] + rows)


def build_report(df: pd.DataFrame, supplier_summary: pd.DataFrame, report_path: Path) -> None:
    report_path.parent.mkdir(parents=True, exist_ok=True)

    late_only = df[df["PromisedSlackDays"] > 0]
    overall_on_time = df["OnTimeFlag"].mean()
    overall_avg_lateness = late_only["PromisedSlackDays"].mean() if not late_only.empty else 0.0
    total_spend = (df["Quantity"] * df["UnitCost"]).sum()
    expedited_spend = (df.loc[df["Expedited"], "Quantity"] * df.loc[df["Expedited"], "UnitCost"]).sum()
    expedited_rate = df["Expedited"].mean()
    defect_rate = df["DefectFlag"].mean()
    report_date = df["DeliveredDate"].max().strftime("%Y-%m-%d")

    highest_risk = supplier_summary.iloc[0]
    highest_late_pct = supplier_summary.sort_values("LateRate", ascending=False).iloc[0]
    highest_avg_late = supplier_summary.sort_values("AvgLatenessLateOnly", ascending=False).iloc[0]
    highest_defect = supplier_summary.sort_values("DefectRate", ascending=False).iloc[0]

    worst_category = (
        df.groupby("PartCategory")
        .agg(LateRate=("OnTimeFlag", lambda x: 1 - x.mean()))
        .sort_values("LateRate", ascending=False)
        .iloc[0]
    )

    top_by_avg_late = ", ".join(
        supplier_summary.sort_values("AvgLatenessLateOnly", ascending=False).head(3)["Supplier"].tolist()
    )
    top_by_late_rate = ", ".join(
        supplier_summary.sort_values("LateRate", ascending=False).head(3)["Supplier"].tolist()
    )

    summary_md = f"""# Supply Chain KPI Summary
## Overview (key totals + overall KPIs)
- Total deliveries analyzed: **{len(df)}**
- Report date: **{report_date}**
- Supplier count: **{df['Supplier'].nunique()}**
- Overall on-time rate: **{pct(overall_on_time)}**
- Average lateness (late deliveries only): **{overall_avg_lateness:.2f} days**
- Total spend: **{money(total_spend)}**
- Expedited spend: **{money(expedited_spend)}** ({pct(expedited_spend / total_spend) if total_spend else '0.0%'})
- Expedited shipment rate: **{pct(expedited_rate)}**
- Overall defect rate: **{pct(defect_rate)}**
- Top late suppliers (avg lateness): **{top_by_avg_late}**
- Top late suppliers (% late): **{top_by_late_rate}**

## Executive Summary (4–6 bullets)
- **{highest_risk['Supplier']}** remains the highest composite supplier risk at **{highest_risk['RiskScore']:.1f}/100**, and should stay on a formal recovery plan.
- **{highest_late_pct['Supplier']}** shows the highest late delivery rate at **{pct(highest_late_pct['LateRate'])}**, indicating sustained schedule reliability pressure.
- **{highest_avg_late['Supplier']}** has the greatest delay severity, averaging **{highest_avg_late['AvgLatenessLateOnly']:.2f}** late days when commitments are missed.
- **{worst_category.name}** is the leading bottleneck category with a late rate of **{pct(worst_category['LateRate'])}**, driving downstream flow instability.
- Quality risk is concentrated at **{highest_defect['Supplier']}**, which records the highest defect rate at **{pct(highest_defect['DefectRate'])}** and warrants targeted containment.
- Expedited logistics account for **{pct(expedited_rate)}** of shipments but **{pct(expedited_spend / total_spend) if total_spend else '0.0%'}** of spend, confirming a meaningful premium for schedule protection.

## Supplier Performance Table (Top 10 suppliers by risk score)
{supplier_table_markdown(supplier_summary)}

## Top Late Deliveries
{top_late_deliveries_markdown(df)}

## Bottleneck Categories (PartCategory late-rate)
{category_table_markdown(df)}

## Quality Summary (defect stats)
- Total defective deliveries: **{int(df['DefectFlag'].sum())}**
- Overall defect rate: **{pct(defect_rate)}**
- Highest defect supplier: **{highest_defect['Supplier']}** ({pct(highest_defect['DefectRate'])})

## Notes (definitions: on-time, lateness, risk score)
- On-time definition: `OnTimeFlag = DeliveredDate <= PromisedDate`
- Lateness definition: `PromisedSlackDays = DeliveredDate - PromisedDate` (negative = early, positive = late)
- Lead time definition: `LeadTimeDays = DeliveredDate - RequestedDate`
- Risk score formula:
  - `LateRateNorm = min-max normalized late rate`
  - `AvgLatenessNorm = min-max normalized avg late days (late-only)`
  - `DefectRateNorm = min-max normalized defect rate`
  - `RiskScore = 100 * (0.50 * LateRateNorm + 0.30 * AvgLatenessNorm + 0.20 * DefectRateNorm)`
"""
    report_path.write_text(summary_md, encoding="utf-8")


def main() -> None:
    base_dir = Path(__file__).resolve().parents[1]
    data_path = base_dir / "data" / "supplier_deliveries.csv"
    report_path = base_dir / "outputs" / "reports" / "supply_chain_summary.md"
    charts_dir = base_dir / "outputs" / "charts"

    if not data_path.exists():
        raise FileNotFoundError(f"Missing input data file: {data_path}")

    df = pd.read_csv(data_path, parse_dates=["RequestedDate", "PromisedDate", "DeliveredDate"])
    df["LeadTimeDays"] = (df["DeliveredDate"] - df["RequestedDate"]).dt.days
    df["PromisedSlackDays"] = (df["DeliveredDate"] - df["PromisedDate"]).dt.days
    df["OnTimeFlag"] = df["DeliveredDate"] <= df["PromisedDate"]

    supplier_summary = build_supplier_summary(df)
    save_charts(df, supplier_summary, charts_dir)
    build_report(df, supplier_summary, report_path)

    print(f"Report written: {report_path}")
    print(f"Charts written to: {charts_dir}")


if __name__ == "__main__":
    main()
