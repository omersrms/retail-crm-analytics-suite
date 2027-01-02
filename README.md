# Retail & CRM Analytics Suite (SQL + Python + BI-Ready Outputs)

[![Analytics Pipeline CI](https://github.com/omersrms/retail-crm-analytics-suite/actions/workflows/ci.yml/badge.svg)](https://github.com/omersrms/retail-crm-analytics-suite/actions/workflows/ci.yml)

An end-to-end commercial analytics showcase built on a **reproducible synthetic multi-store retail dataset**. It demonstrates how raw transactional, campaign, inventory, and receivables data are transformed into executive KPIs and BI-ready tables.

> **Data Privacy Note:** All datasets in this repository are 100% synthetically generated with a fixed random seed (`seed=42`). No proprietary or confidential company data is used.

---

## Business Questions Answered

1. **Customer Segmentation (RFM):** Which customers drive revenue (`Champions`, `Loyal`), which are slipping (`At Risk`), and where should CRM retention spend focus?
2. **Campaign Performance & ROI:** Which promotional campaigns generate net incremental revenue vs. pure discount cannibalization?
3. **Inventory & Collections Health:** Which store/category pairs suffer from overstock (high DSI / low turnover), and what is the accounts receivable aging risk (`0-30`, `31-60`, `61-90`, `90+` days)?

---

## Architecture

```mermaid
flowchart LR
    A[generate_synthetic_data.py] --> B[(SQLite Retail Warehouse)]
    B --> C[01_rfm_segmentation.sql]
    B --> D[02_campaign_roi_and_uplift.sql]
    B --> E[03_inventory_and_collections_kpis.sql]
    C --> F[outputs/rfm_summary.csv]
    D --> G[outputs/campaign_roi.csv]
    E --> H[outputs/inventory_kpis.csv & collections_aging.csv]
    F & G & H --> I[Power BI / Executive Reporting]
```

---

## Quickstart

```bash
pip install -r requirements.txt
python src/generate_synthetic_data.py
python src/run_analytics_pipeline.py
```

### Generated Outputs (`outputs/`)
- `rfm_customer_tiers.csv` — Customer-level RFM scores & segment labels
- `rfm_summary.csv` — Segment-level revenue share, AOV, and customer count
- `campaign_roi.csv` — Campaign spend, attributed revenue, ROI %, and redemption rate
- `inventory_kpis.csv` — Store × category turnover, Days Sales of Inventory (DSI), and overstock flags
- `collections_aging.csv` — Receivables aging buckets and collection efficiency rate

---

## Repository Structure

```text
retail-crm-analytics-suite/
├── sql/
│   ├── 01_rfm_segmentation.sql
│   ├── 02_campaign_roi_and_uplift.sql
│   └── 03_inventory_and_collections_kpis.sql
├── src/
│   ├── generate_synthetic_data.py
│   └── run_analytics_pipeline.py
├── requirements.txt
└── README.md
```
