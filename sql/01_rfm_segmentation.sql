-- 01_rfm_segmentation.sql
-- Computes customer-level Recency, Frequency, and Monetary (RFM) scores
-- using NTILE(5) window functions and maps customers into actionable CRM tiers.

WITH customer_metrics AS (
    SELECT
        t.customer_id,
        CAST(julianday('2026-12-01') - julianday(MAX(t.transaction_date)) AS INTEGER) AS recency_days,
        COUNT(DISTINCT t.transaction_id) AS frequency,
        ROUND(SUM(t.net_amount_try), 2) AS monetary_try
    FROM transactions t
    GROUP BY t.customer_id
),
rfm_scores AS (
    SELECT
        customer_id,
        recency_days,
        frequency,
        monetary_try,
        NTILE(5) OVER (ORDER BY recency_days DESC) AS r_score,
        NTILE(5) OVER (ORDER BY frequency ASC) AS f_score,
        NTILE(5) OVER (ORDER BY monetary_try ASC) AS m_score
    FROM customer_metrics
),
tiered AS (
    SELECT
        customer_id,
        recency_days,
        frequency,
        monetary_try,
        r_score,
        f_score,
        m_score,
        CASE
            WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'Champions'
            WHEN r_score >= 3 AND f_score >= 3 THEN 'Loyal'
            WHEN r_score >= 4 AND f_score <= 2 THEN 'Recent / Potential'
            WHEN r_score <= 2 AND f_score >= 3 THEN 'At Risk'
            ELSE 'Hibernating'
        END AS rfm_segment
    FROM rfm_scores
)
SELECT
    rfm_segment,
    COUNT(*) AS customer_count,
    ROUND(AVG(recency_days), 1) AS avg_recency_days,
    ROUND(AVG(frequency), 2) AS avg_frequency,
    ROUND(SUM(monetary_try), 2) AS total_revenue_try,
    ROUND(100.0 * SUM(monetary_try) / SUM(SUM(monetary_try)) OVER (), 2) AS revenue_share_pct
FROM tiered
GROUP BY rfm_segment
ORDER BY total_revenue_try DESC;
