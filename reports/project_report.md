# Project Report — Credit Card Transaction and Fraud Pattern Analysis

## 1. Problem Statement
Credit card transaction data can contain a small proportion of fraudulent activity. This project uses explainable transaction rules and SQL window functions to identify suspicious transactions, compare alerts with known labels, and report precision and recall.

## 2. Objectives
- Clean transaction records and remove exact duplicates.
- Handle imbalanced legitimate/fraud classes.
- Implement at least three transparent fraud rules.
- Use a rolling 10-minute card-level velocity check.
- Evaluate flagged transactions against labelled fraud.
- Review midnight-crossing transaction pairs.
- Present results in a Power BI flagged-transaction dashboard.

## 3. Fraud Rules
1. High amount: amount >= 2,500 sample units.
2. Velocity: at least 3 transactions on the same card in a rolling 10-minute window.
3. Foreign high-value: country is not India and amount >= 1,200 sample units.
A transaction is flagged if one or more rules trigger.

## 4. Metrics
TP = flagged and labelled fraud; FP = flagged but legitimate; FN = unflagged but labelled fraud; TN = unflagged and legitimate.
Precision = TP/(TP+FP). Recall = TP/(TP+FN). F1 = harmonic mean of precision and recall. Accuracy is not used as the principal measure because the positive class is rare.

## 5. Required Test Cases
| Test case | Expected handling |
|---|---|
| Imbalanced classes | Report fraud prevalence and use precision/recall |
| Duplicate transaction rows | Detect exact duplicates and remove before evaluation |
| Midnight time edge | Rolling elapsed-time window crosses midnight correctly |
| High amount | Rule flag at or above configured threshold |
| Velocity | Flag third and subsequent transactions within 10 minutes |
| Foreign high value | Flag non-India transaction at configured amount |
| False positive | Count legitimate flagged transaction as FP |
| False negative | Count missed labelled fraud as FN |

## 6. Acceptance Criteria
- At least 3 fraud rules implemented.
- Flagged count compared against fraud labels.
- Precision and recall calculated and reported.
- SQL velocity logic uses analytic window functions.
- Duplicate, imbalance and midnight cases are documented.
- Power BI flagged-transaction view supports filtering and drill-through.

## 7. Limitations
This project uses synthetic data and illustrative thresholds. Rules may miss fraud and flag legitimate activity. Country alone is not a reliable fraud signal. Production systems require secure access controls, privacy safeguards, model governance, real-time architecture, calibrated thresholds and human investigation.

## 8. Conclusion
The project demonstrates a complete explainable fraud-analysis workflow using Python, Oracle SQL and Power BI, with emphasis on class imbalance, transaction velocity, evaluation metrics and operational review.
