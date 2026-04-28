-- SLA breach report
SELECT
    payer_id,
    COUNT(*) AS sla_breach_count
FROM claims
WHERE processing_time_days > 30
GROUP BY payer_id
ORDER BY sla_breach_count DESC, payer_id;

-- Claim status summary
SELECT
    "claim_status (pending/approved/denied/processing)" AS claim_status,
    COUNT(*) AS claim_count,
    ROUND(SUM(COALESCE(paid_amount, 0)), 2) AS total_paid_amount
FROM claims
GROUP BY "claim_status (pending/approved/denied/processing)"
ORDER BY claim_count DESC, claim_status;

-- Provider performance
SELECT
    provider_id,
    ROUND(AVG(processing_time_days), 2) AS avg_processing_time_days
FROM claims
GROUP BY provider_id
ORDER BY avg_processing_time_days DESC, provider_id;

-- Daily processing volume (last 30 days)
SELECT
    DATE(claim_date) AS claim_day,
    COUNT(*) AS claim_count
FROM claims
WHERE DATE(claim_date) >= DATE('now', '-30 day')
GROUP BY DATE(claim_date)
ORDER BY claim_day;

-- Anomaly detection
SELECT
    claim_id,
    patient_id,
    provider_id,
    billed_amount,
    paid_amount,
    payer_id
FROM claims
WHERE paid_amount > billed_amount
ORDER BY claim_id;

-- Denial rate by payer
SELECT
    payer_id,
    COUNT(*) AS total_claims,
    SUM(CASE WHEN LOWER("claim_status (pending/approved/denied/processing)") = 'denied' THEN 1 ELSE 0 END) AS denied_claims,
    ROUND(
        100.0 * SUM(CASE WHEN LOWER("claim_status (pending/approved/denied/processing)") = 'denied' THEN 1 ELSE 0 END)
        / NULLIF(COUNT(*), 0),
        2
    ) AS denial_rate_pct
FROM claims
GROUP BY payer_id
ORDER BY denial_rate_pct DESC, payer_id;
