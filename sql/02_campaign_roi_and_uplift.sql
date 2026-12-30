-- 02_campaign_roi_and_uplift.sql
-- Evaluates campaign-attributed orders, discount cost, net revenue, and ROI.

WITH campaign_tx AS (
    SELECT
        campaign_id,
        COUNT(DISTINCT transaction_id) AS attributed_orders,
        COUNT(DISTINCT customer_id) AS unique_buyers,
        ROUND(SUM(gross_amount_try), 2) AS gross_revenue_try,
        ROUND(SUM(discount_try), 2) AS total_discount_try,
        ROUND(SUM(net_amount_try), 2) AS net_revenue_try,
        ROUND(AVG(net_amount_try), 2) AS avg_order_value_try
    FROM transactions
    WHERE campaign_id IS NOT NULL AND campaign_id != ''
    GROUP BY campaign_id
)
SELECT
    c.campaign_id,
    c.campaign_name,
    c.spend_try,
    COALESCE(ct.attributed_orders, 0) AS attributed_orders,
    COALESCE(ct.unique_buyers, 0) AS unique_buyers,
    COALESCE(ct.net_revenue_try, 0) AS net_revenue_try,
    COALESCE(ct.total_discount_try, 0) AS total_discount_try,
    COALESCE(ct.avg_order_value_try, 0) AS avg_order_value_try,
    ROUND(
        100.0 * (COALESCE(ct.net_revenue_try, 0) - c.spend_try) / NULLIF(c.spend_try, 0),
        2
    ) AS net_roi_pct
FROM campaigns c
LEFT JOIN campaign_tx ct ON c.campaign_id = ct.campaign_id
ORDER BY net_roi_pct DESC;
