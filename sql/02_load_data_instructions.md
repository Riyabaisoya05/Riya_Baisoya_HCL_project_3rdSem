# Oracle SQL Developer CSV Import
1. Run `01_create_tables.sql`.
2. Use Import Data on `CREDIT_CARD_TRANSACTIONS`.
3. Select `data/credit_card_transactions.csv`; first row contains headers.
4. Map columns by name and parse `TRANSACTION_TIMESTAMP` as `YYYY-MM-DD HH24:MI:SS`.
5. The CSV includes exact duplicate rows for testing. Since `TRANSACTION_ID` is a primary key, deduplicate in a staging table or use the Python-cleaned `flagged_transactions.csv` for loading the final unique rows.
6. Validate label distribution and transaction count after loading.
