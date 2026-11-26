# Power BI Dashboard Guide

## Data model
Import the deduplicated `reports/flagged_transactions.csv` or Oracle `VW_FRAUD_RULE_FLAGS`. Keep `TRANSACTION_ID` unique. Use transaction timestamp as a date/time field; create a date table for trend visuals.

## Page 1 — Fraud Monitoring Overview
- KPI cards: Transactions, Labelled Fraud, Flagged Transactions, Precision, Recall, Flag Rate
- Line chart: transaction and flagged counts by date
- Bar chart: flagged transactions by channel
- Donut: fraud label distribution
- Slicers: date, country, channel, rule flag

## Page 2 — Flagged Transaction Review
Table: transaction ID, card ID, timestamp, amount, country, channel, velocity count, triggered rules, is_fraud.
Conditional formatting: flagged rows and labelled fraud.
Drill-through by card ID to transaction history.

## Page 3 — Rule Performance
- Confusion matrix counts: TP, FP, FN, TN
- Rule comparison: number flagged by high amount, velocity and foreign high-value
- Precision and recall cards
- Table: rule, flagged count, labelled fraud count, fraud share

## Cautions
Labels are synthetic. Do not treat rules as a production fraud model. A flagged transaction is a review candidate, not proof of fraud. A low false-positive rate and useful recall must be balanced; the threshold depends on the bank's operational costs and risk appetite.
