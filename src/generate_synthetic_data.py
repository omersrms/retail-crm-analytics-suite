"""Generate reproducible synthetic multi-store retail & CRM datasets."""

from pathlib import Path
import numpy as np
import pandas as pd

SEED = 42
DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def generate_all(seed: int = SEED) -> None:
    rng = np.random.default_rng(seed)
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    stores = ["IST-01", "IST-02", "IST-03", "ANK-01", "IZM-01"]
    categories = ["Apparel", "Footwear", "Home", "Accessories", "Cosmetics"]
    channels = ["Store", "Online", "MobileApp"]

    # 1. Customers (1,500 customers)
    n_customers = 1500
    customer_ids = [f"CUST-{i:05d}" for i in range(1, n_customers + 1)]
    signup_offsets = rng.integers(30, 730, size=n_customers)
    ref_date = pd.Timestamp("2026-12-01")
    customers = pd.DataFrame({
        "customer_id": customer_ids,
        "home_store": rng.choice(stores, size=n_customers, p=[0.28, 0.24, 0.18, 0.16, 0.14]),
        "signup_date": [(ref_date - pd.Timedelta(days=int(d))).strftime("%Y-%m-%d") for d in signup_offsets],
        "loyalty_member": rng.choice([0, 1], size=n_customers, p=[0.35, 0.65]),
    })

    # 2. Campaigns (6 campaigns)
    campaigns = pd.DataFrame([
        {"campaign_id": "CMP-01", "campaign_name": "Spring Loyalty 15%", "start_date": "2026-03-01", "end_date": "2026-03-31", "spend_try": 180000.0},
        {"campaign_id": "CMP-02", "campaign_name": "Mid-Season Flash", "start_date": "2026-05-10", "end_date": "2026-05-25", "spend_try": 120000.0},
        {"campaign_id": "CMP-03", "campaign_name": "Summer Basket Boost", "start_date": "2026-07-01", "end_date": "2026-07-31", "spend_try": 240000.0},
        {"campaign_id": "CMP-04", "campaign_name": "Back to School", "start_date": "2026-09-01", "end_date": "2026-09-20", "spend_try": 160000.0},
        {"campaign_id": "CMP-05", "campaign_name": "Win-Back At-Risk", "start_date": "2026-10-05", "end_date": "2026-10-31", "spend_try": 95000.0},
        {"campaign_id": "CMP-06", "campaign_name": "November Mega CRM", "start_date": "2026-11-01", "end_date": "2026-11-30", "spend_try": 310000.0},
    ])

    # 3. Transactions (12,000 orders across 2026)
    n_tx = 12000
    tx_customers = rng.choice(customer_ids, size=n_tx)
    tx_days = rng.integers(0, 334, size=n_tx)
    tx_dates = [pd.Timestamp("2026-01-01") + pd.Timedelta(days=int(d)) for d in tx_days]
    tx_categories = rng.choice(categories, size=n_tx, p=[0.34, 0.24, 0.16, 0.14, 0.12])
    base_amounts = rng.lognormal(mean=7.1, sigma=0.65, size=n_tx).round(2)

    tx_campaign_ids = []
    discounts = []
    for dt, amt in zip(tx_dates, base_amounts):
        matched = None
        for _, c in campaigns.iterrows():
            if pd.Timestamp(c["start_date"]) <= dt <= pd.Timestamp(c["end_date"]):
                if rng.random() < 0.42:
                    matched = c["campaign_id"]
                break
        tx_campaign_ids.append(matched if matched else "")
        discounts.append(round(amt * rng.uniform(0.08, 0.18), 2) if matched else 0.0)

    transactions = pd.DataFrame({
        "transaction_id": [f"TX-{i:06d}" for i in range(1, n_tx + 1)],
        "customer_id": tx_customers,
        "store_id": rng.choice(stores, size=n_tx, p=[0.28, 0.24, 0.18, 0.16, 0.14]),
        "category": tx_categories,
        "channel": rng.choice(channels, size=n_tx, p=[0.62, 0.23, 0.15]),
        "transaction_date": [d.strftime("%Y-%m-%d") for d in tx_dates],
        "gross_amount_try": base_amounts,
        "discount_try": discounts,
        "net_amount_try": (base_amounts - np.array(discounts)).round(2),
        "campaign_id": tx_campaign_ids,
    })

    # 4. Inventory snapshots (store x category)
    inv_rows = []
    for store in stores:
        for cat in categories:
            cogs_90d = float(rng.uniform(450000, 1850000))
            avg_inventory = float(cogs_90d * rng.uniform(0.35, 1.25))
            inv_rows.append({
                "store_id": store,
                "category": cat,
                "avg_inventory_value_try": round(avg_inventory, 2),
                "cogs_90d_try": round(cogs_90d, 2),
            })
    inventory = pd.DataFrame(inv_rows)

    # 5. Accounts receivable / installment collections (800 invoices)
    n_rec = 800
    due_offsets = rng.integers(-15, 120, size=n_rec)
    invoice_amounts = rng.lognormal(mean=7.6, sigma=0.6, size=n_rec).round(2)
    paid_ratios = np.where(due_offsets <= 0, rng.uniform(0.85, 1.0, size=n_rec),
                  np.where(due_offsets <= 30, rng.uniform(0.65, 1.0, size=n_rec),
                  np.where(due_offsets <= 60, rng.uniform(0.35, 0.9, size=n_rec),
                           rng.uniform(0.10, 0.65, size=n_rec))))
    paid_amounts = (invoice_amounts * paid_ratios).round(2)
    receivables = pd.DataFrame({
        "invoice_id": [f"INV-{i:05d}" for i in range(1, n_rec + 1)],
        "customer_id": rng.choice(customer_ids, size=n_rec),
        "store_id": rng.choice(stores, size=n_rec),
        "days_past_due": np.maximum(0, due_offsets),
        "invoice_amount_try": invoice_amounts,
        "collected_amount_try": paid_amounts,
    })

    customers.to_csv(DATA_DIR / "customers.csv", index=False)
    campaigns.to_csv(DATA_DIR / "campaigns.csv", index=False)
    transactions.to_csv(DATA_DIR / "transactions.csv", index=False)
    inventory.to_csv(DATA_DIR / "inventory_snapshots.csv", index=False)
    receivables.to_csv(DATA_DIR / "receivables.csv", index=False)
    print(f"Generated synthetic datasets in {DATA_DIR}")


if __name__ == "__main__":
    generate_all()
