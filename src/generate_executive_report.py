"""Generate a Markdown executive KPI report from SQL pipeline CSV outputs."""

from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "outputs"


def _df_to_markdown_table(df: pd.DataFrame) -> str:
    headers = " | ".join(df.columns)
    sep = " | ".join(["---"] * len(df.columns))
    rows = [" | ".join(str(v) for v in row) for row in df.itertuples(index=False)]
    return "\n".join([f"| {headers} |", f"| {sep} |"] + [f"| {r} |" for r in rows])


def generate_report() -> Path:
    rfm = pd.read_csv(OUT_DIR / "rfm_summary.csv")
    camp = pd.read_csv(OUT_DIR / "campaign_roi.csv")
    inv = pd.read_csv(OUT_DIR / "inventory_kpis.csv")
    coll = pd.read_csv(OUT_DIR / "collections_aging.csv")

    overstock = inv[inv["inventory_status"] == "Overstock Risk"]
    top_campaign = camp.iloc[0]
    high_risk_coll = coll[coll["aging_bucket"].isin(["03_61-90_Days", "04_90+_Days"])]

    lines = [
        "# Executive Retail & CRM Analytics Report",
        "",
        "Automated summary generated from reproducible SQL pipeline outputs.",
        "",
        "## Key Highlights",
        f"- **Top ROI Campaign:** `{top_campaign['campaign_name']}` ({top_campaign['net_roi_pct']}% net ROI, {top_campaign['attributed_orders']} attributed orders).",
        f"- **Overstock Watchlist:** `{len(overstock)}` store-category pairs exceed 85 Days Sales of Inventory (DSI).",
        f"- **60+ Days Past-Due Open Balance:** `{high_risk_coll['open_balance_try'].sum():,.2f} TRY` across `{int(high_risk_coll['invoice_count'].sum())}` invoices.",
        "",
        "## 1. RFM Customer Segmentation",
        _df_to_markdown_table(rfm),
        "",
        "## 2. Campaign ROI Performance",
        _df_to_markdown_table(camp),
        "",
        "## 3. Accounts Receivable Aging",
        _df_to_markdown_table(coll),
        "",
    ]

    report_path = OUT_DIR / "EXECUTIVE_SUMMARY.md"
    report_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Executive report written to {report_path}")
    return report_path


if __name__ == "__main__":
    generate_report()
