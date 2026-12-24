SELECT contract,
       tenure_band,
       COUNT(*) AS customers,
       ROUND(100.0 * AVG(churned), 1) AS churn_rate_pct
FROM customers
GROUP BY contract, tenure_band
ORDER BY churn_rate_pct DESC;
