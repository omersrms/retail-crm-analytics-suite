-- 03_inventory_and_collections_kpis.sql
-- Part A: Store x Category Inventory Turnover and Days Sales of Inventory (DSI)
-- Part B: Accounts Receivable Aging Buckets and Collection Efficiency

-- [QUERY: INVENTORY_KPIS]
SELECT
    store_id,
    category,
    avg_inventory_value_try,
    cogs_90d_try,
    ROUND((cogs_90d_try * 4.0) / NULLIF(avg_inventory_value_try, 0), 2) AS annualized_turnover,
    ROUND(90.0 * avg_inventory_value_try / NULLIF(cogs_90d_try, 0), 1) AS days_sales_inventory,
    CASE
        WHEN (90.0 * avg_inventory_value_try / NULLIF(cogs_90d_try, 0)) > 85 THEN 'Overstock Risk'
        WHEN (90.0 * avg_inventory_value_try / NULLIF(cogs_90d_try, 0)) < 40 THEN 'Stockout Watch'
        ELSE 'Healthy'
    END AS inventory_status
FROM inventory_snapshots
ORDER BY days_sales_inventory DESC;

-- [QUERY: COLLECTIONS_AGING]
SELECT
    CASE
        WHEN days_past_due = 0 THEN '00_Current'
        WHEN days_past_due <= 30 THEN '01_1-30_Days'
        WHEN days_past_due <= 60 THEN '02_31-60_Days'
        WHEN days_past_due <= 90 THEN '03_61-90_Days'
        ELSE '04_90+_Days'
    END AS aging_bucket,
    COUNT(*) AS invoice_count,
    ROUND(SUM(invoice_amount_try), 2) AS total_invoiced_try,
    ROUND(SUM(collected_amount_try), 2) AS total_collected_try,
    ROUND(SUM(invoice_amount_try - collected_amount_try), 2) AS open_balance_try,
    ROUND(100.0 * SUM(collected_amount_try) / NULLIF(SUM(invoice_amount_try), 0), 2) AS collection_rate_pct
FROM receivables
GROUP BY aging_bucket
ORDER BY aging_bucket ASC;
