SELECT complaint,
       activity,
       COUNT(*) AS customers,
       ROUND(100.0 * AVG(churned), 1) AS churn_rate_pct
FROM customers
GROUP BY complaint, activity
ORDER BY churn_rate_pct DESC;
