"""Run all SQL analytics modules against SQLite and export BI-ready CSVs."""

from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
SQL_DIR = ROOT / "sql"
OUT_DIR = ROOT / "outputs"


def load_warehouse(conn: sqlite3.Connection) -> None:
    tables = {
        "customers": DATA_DIR / "customers.csv",
        "campaigns": DATA_DIR / "campaigns.csv",
        "transactions": DATA_DIR / "transactions.csv",
        "inventory_snapshots": DATA_DIR / "inventory_snapshots.csv",
        "receivables": DATA_DIR / "receivables.csv",
    }
    for name, path in tables.items():
        if not path.exists():
            raise FileNotFoundError(f"Missing {path}. Run src/generate_synthetic_data.py first.")
        pd.read_csv(path).to_sql(name, conn, if_exists="replace", index=False)


def run_pipeline() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(":memory:") as conn:
        load_warehouse(conn)

        rfm_df = pd.read_sql_query((SQL_DIR / "01_rfm_segmentation.sql").read_text(encoding="utf-8"), conn)
        rfm_df.to_csv(OUT_DIR / "rfm_summary.csv", index=False)

        camp_df = pd.read_sql_query((SQL_DIR / "02_campaign_roi_and_uplift.sql").read_text(encoding="utf-8"), conn)
        camp_df.to_csv(OUT_DIR / "campaign_roi.csv", index=False)

        inv_coll_sql = (SQL_DIR / "03_inventory_and_collections_kpis.sql").read_text(encoding="utf-8")
        parts = inv_coll_sql.split("-- [QUERY: COLLECTIONS_AGING]")
        inv_df = pd.read_sql_query(parts[0], conn)
        coll_df = pd.read_sql_query(parts[1], conn)

        inv_df.to_csv(OUT_DIR / "inventory_kpis.csv", index=False)
        coll_df.to_csv(OUT_DIR / "collections_aging.csv", index=False)

    print("\n=== 1. RFM SEGMENTATION SUMMARY ===")
    print(rfm_df.to_string(index=False))
    print("\n=== 2. CAMPAIGN ROI SUMMARY ===")
    print(camp_df.to_string(index=False))
    print("\n=== 3. COLLECTIONS AGING SUMMARY ===")
    print(coll_df.to_string(index=False))
    print(f"\nExported BI-ready tables to {OUT_DIR}")


if __name__ == "__main__":
    run_pipeline()
