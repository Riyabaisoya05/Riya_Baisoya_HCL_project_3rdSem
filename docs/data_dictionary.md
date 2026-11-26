# Data Dictionary

| Column | Meaning |
|---|---|
| transaction_id | Unique transaction identifier |
| card_id | Fictional card/account identifier |
| transaction_timestamp | Transaction date and time |
| amount | Transaction amount in illustrative sample currency units |
| country | Transaction country |
| channel | POS, Online, ATM or Contactless |
| merchant_id | Fictional merchant identifier |
| is_fraud | Ground-truth label: 1 fraud, 0 legitimate |

Grain: one row per transaction. Exact duplicate rows are intentionally injected for data-quality testing.
