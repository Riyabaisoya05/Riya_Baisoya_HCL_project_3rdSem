# Project 07 — Credit Card Transaction and Fraud Pattern Analysis

## Project-list alignment
- **Domain:** Banking and finance
- **Python focus:** Outlier and rule-based fraud flags
- **Oracle SQL focus:** Window functions for transaction velocity checks
- **Power BI focus:** Flagged-transaction view
- **Required checks:** Imbalanced classes, duplicate transactions, midnight time edge cases
- **Acceptance:** At least 3 fraud rules; flagged vs labelled fraud comparison; precision and recall reported

## Objective
Build an explainable fraud-screening prototype that flags suspicious card transactions using transparent rules, evaluates those flags against known labels, and presents the results in a Power BI dashboard.

## Dataset
`data/credit_card_transactions.csv` is a synthetic teaching dataset with labelled fraud examples and intentionally duplicated rows. It is **not real bank data** and does not represent actual cardholder behaviour. All card, merchant and transaction identifiers are fictional.

## Run
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python python/analyse_fraud.py
```
Outputs are written to `reports/`.

## Fraud rules
1. **High amount:** amount >= ₹2,500 (sample currency unit is illustrative).
2. **Velocity:** 3 or more transactions on the same card within a rolling 10-minute window.
3. **Unusual foreign high-value:** transaction country is not India and amount >= ₹1,200.
A transaction is rule-flagged if any rule fires. These are educational heuristics, not a deployable bank fraud model.

## Evaluation
- Positive class: `is_fraud = 1`.
- Precision = TP / (TP + FP).
- Recall = TP / (TP + FN).
- F1 = harmonic mean of precision and recall.
- Accuracy is not used as the headline metric because fraud labels are highly imbalanced.
- Rule flags are compared against the synthetic ground-truth label after exact duplicate removal.

## Timestamp and midnight handling
All timestamps are parsed as full datetimes. The 10-minute velocity window uses actual elapsed time, not calendar date grouping, so transactions at 23:57 and 00:03 are treated as six minutes apart. Timestamps are naive sample-local times; a production system must store timezone-aware UTC timestamps and define a cardholder/account timezone policy.

## Project structure
- `data/`: synthetic labelled transaction CSV
- `python/`: cleaning, rule flags, metrics and charts
- `sql/`: Oracle DDL, load notes, window-function rules and evaluation queries
- `powerbi/`: DAX measures and dashboard guide
- `reports/`: flagged transactions, metrics, confusion matrix and quality report
- `docs/`: data dictionary and ER diagram

## Limitations
Fraud rules are not a substitute for supervised risk modelling, human review, issuer controls, or regulatory compliance. False positives can inconvenience genuine customers; false negatives remain possible. Never use this sample to make real financial decisions.
