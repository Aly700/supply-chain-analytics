# Supply Chain KPI Summary
## Overview (key totals + overall KPIs)
- Total deliveries analyzed: **357**
- Report date: **2026-02-03**
- Supplier count: **10**
- Overall on-time rate: **83.5%**
- Average lateness (late deliveries only): **3.24 days**
- Total spend: **$14,174,832.42**
- Expedited spend: **$2,986,095.54** (21.1%)
- Expedited shipment rate: **16.2%**
- Overall defect rate: **2.2%**
- Top late suppliers (avg lateness): **Nordic Avio, Pacific Circuits, AeroStruct Canada**
- Top late suppliers (% late): **Pacific Circuits, Maple Forge, Nordic Avio**

## Executive Summary (4–6 bullets)
- **Pacific Circuits** remains the highest composite supplier risk at **94.6/100**, and should stay on a formal recovery plan.
- **Pacific Circuits** shows the highest late delivery rate at **36.7%**, indicating sustained schedule reliability pressure.
- **Nordic Avio** has the greatest delay severity, averaging **4.00** late days when commitments are missed.
- **Avionics** is the leading bottleneck category with a late rate of **21.2%**, driving downstream flow instability.
- Quality risk is concentrated at **NovaWing Systems**, which records the highest defect rate at **7.7%** and warrants targeted containment.
- Expedited logistics account for **16.2%** of shipments but **21.1%** of spend, confirming a meaningful premium for schedule protection.

## Supplier Performance Table (Top 10 suppliers by risk score)
| Supplier | Deliveries | On-Time Rate | Late Rate | Avg Lateness (Late-Only Days) | Defect Rate | Risk Score |
|---|---:|---:|---:|---:|---:|---:|
| Pacific Circuits | 30 | 63.3% | 36.7% | 3.82 | 6.7% | 94.6 |
| Nordic Avio | 29 | 79.3% | 20.7% | 4.00 | 3.4% | 61.7 |
| Maple Forge | 39 | 71.8% | 28.2% | 3.27 | 2.6% | 61.3 |
| NovaWing Systems | 39 | 82.1% | 17.9% | 2.43 | 7.7% | 44.5 |
| AeroStruct Canada | 30 | 86.7% | 13.3% | 3.75 | 0.0% | 36.5 |
| GreatLakes Dynamics | 31 | 80.6% | 19.4% | 3.00 | 0.0% | 35.5 |
| EuroWing Metals | 35 | 91.4% | 8.6% | 3.33 | 0.0% | 22.1 |
| Summit FastenTech | 42 | 90.5% | 9.5% | 3.00 | 0.0% | 18.8 |
| Tiger Industrial | 41 | 90.2% | 9.8% | 2.75 | 0.0% | 15.4 |
| BlueSky Components | 41 | 92.7% | 7.3% | 2.00 | 2.4% | 6.3 |

## Top Late Deliveries
| DeliveryID | Supplier | PartCategory | PromisedDate | DeliveredDate | LateDays | Expedited |
|---|---|---|---|---|---:|---|
| D0170 | Pacific Circuits | Electrical | 2025-08-02 | 2025-08-11 | 9 | False |
| D0122 | NovaWing Systems | Avionics | 2025-01-23 | 2025-02-01 | 9 | False |
| D0088 | Nordic Avio | Structures | 2025-10-23 | 2025-10-31 | 8 | False |
| D0199 | AeroStruct Canada | Interiors | 2026-01-02 | 2026-01-09 | 7 | False |
| D0099 | Maple Forge | Fasteners | 2025-10-19 | 2025-10-26 | 7 | False |
| D0263 | Pacific Circuits | Avionics | 2025-05-07 | 2025-05-14 | 7 | False |
| D0202 | AeroStruct Canada | Electrical | 2025-10-31 | 2025-11-06 | 6 | False |
| D0116 | Nordic Avio | Structures | 2025-11-09 | 2025-11-15 | 6 | False |
| D0004 | Summit FastenTech | Avionics | 2025-09-14 | 2025-09-20 | 6 | True |
| D0343 | Maple Forge | Electrical | 2025-09-06 | 2025-09-12 | 6 | True |

## Bottleneck Categories (PartCategory late-rate)
| PartCategory | Deliveries | Late Rate |
|---|---:|---:|
| Avionics | 52 | 21.2% |
| Structures | 75 | 18.7% |
| Fasteners | 62 | 16.1% |
| Electrical | 88 | 14.8% |
| Interiors | 80 | 13.7% |

## Quality Summary (defect stats)
- Total defective deliveries: **8**
- Overall defect rate: **2.2%**
- Highest defect supplier: **NovaWing Systems** (7.7%)

## Notes (definitions: on-time, lateness, risk score)
- On-time definition: `OnTimeFlag = DeliveredDate <= PromisedDate`
- Lateness definition: `PromisedSlackDays = DeliveredDate - PromisedDate` (negative = early, positive = late)
- Lead time definition: `LeadTimeDays = DeliveredDate - RequestedDate`
- Risk score formula:
  - `LateRateNorm = min-max normalized late rate`
  - `AvgLatenessNorm = min-max normalized avg late days (late-only)`
  - `DefectRateNorm = min-max normalized defect rate`
  - `RiskScore = 100 * (0.50 * LateRateNorm + 0.30 * AvgLatenessNorm + 0.20 * DefectRateNorm)`
