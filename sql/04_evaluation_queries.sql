-- Confusion matrix counts
SELECT
  SUM(CASE WHEN is_flagged=1 AND is_fraud=1 THEN 1 ELSE 0 END) true_positive,
  SUM(CASE WHEN is_flagged=1 AND is_fraud=0 THEN 1 ELSE 0 END) false_positive,
  SUM(CASE WHEN is_flagged=0 AND is_fraud=1 THEN 1 ELSE 0 END) false_negative,
  SUM(CASE WHEN is_flagged=0 AND is_fraud=0 THEN 1 ELSE 0 END) true_negative
FROM vw_fraud_rule_flags;

-- Precision and recall
WITH counts AS (
 SELECT
  SUM(CASE WHEN is_flagged=1 AND is_fraud=1 THEN 1 ELSE 0 END) tp,
  SUM(CASE WHEN is_flagged=1 AND is_fraud=0 THEN 1 ELSE 0 END) fp,
  SUM(CASE WHEN is_flagged=0 AND is_fraud=1 THEN 1 ELSE 0 END) fn
 FROM vw_fraud_rule_flags
)
SELECT ROUND(tp/NULLIF(tp+fp,0),4) precision,
       ROUND(tp/NULLIF(tp+fn,0),4) recall
FROM counts;

-- Flagged transactions by channel
SELECT channel, COUNT(*) total_transactions,
       SUM(is_flagged) flagged_transactions,
       SUM(is_fraud) labelled_fraud
FROM vw_fraud_rule_flags
GROUP BY channel ORDER BY flagged_transactions DESC;

-- Fraud prevalence: important because classes are imbalanced
SELECT is_fraud, COUNT(*) transaction_count,
       ROUND(100*COUNT(*)/(SELECT COUNT(*) FROM credit_card_transactions),2) pct
FROM credit_card_transactions GROUP BY is_fraud;

-- Midnight-edge review: pairs on same card spanning midnight but <=10 minutes apart
SELECT a.card_id, a.transaction_id previous_tx, b.transaction_id current_tx,
       a.transaction_timestamp previous_time, b.transaction_timestamp current_time
FROM credit_card_transactions a
JOIN credit_card_transactions b
  ON a.card_id=b.card_id
 AND b.transaction_timestamp>a.transaction_timestamp
 AND b.transaction_timestamp<=a.transaction_timestamp+NUMTODSINTERVAL(10,'MINUTE')
WHERE TRUNC(a.transaction_timestamp)<>TRUNC(b.transaction_timestamp);
