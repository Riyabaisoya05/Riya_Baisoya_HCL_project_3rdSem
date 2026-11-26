-- Rule 1: High transaction amount
-- Rule 2: Rolling 10-minute velocity count using Oracle analytic window
-- Rule 3: Foreign high-value transaction (sample home country: India)

CREATE OR REPLACE VIEW vw_fraud_rule_flags AS
WITH velocity AS (
  SELECT t.*,
         COUNT(*) OVER (
           PARTITION BY card_id
           ORDER BY transaction_timestamp
           RANGE BETWEEN NUMTODSINTERVAL(10,'MINUTE') PRECEDING
                     AND CURRENT ROW
         ) AS velocity_count_10m
  FROM credit_card_transactions t
)
SELECT v.*,
       CASE WHEN amount >= 2500 THEN 1 ELSE 0 END AS rule_high_amount,
       CASE WHEN velocity_count_10m >= 3 THEN 1 ELSE 0 END AS rule_velocity,
       CASE WHEN country <> 'India' AND amount >= 1200 THEN 1 ELSE 0 END AS rule_foreign_high_value,
       CASE WHEN amount >= 2500
              OR velocity_count_10m >= 3
              OR (country <> 'India' AND amount >= 1200)
            THEN 1 ELSE 0 END AS is_flagged
FROM velocity v;

-- Note: Oracle RANGE window with timestamp and interval requires compatible Oracle version.
-- If the version rejects interval RANGE, calculate velocity with a self-join:
-- count same-card transactions whose timestamps are between current timestamp - 10 minutes and current timestamp.
