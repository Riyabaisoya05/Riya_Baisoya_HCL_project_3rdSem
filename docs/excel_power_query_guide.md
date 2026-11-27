# P14 — Excel Power Query and PivotTable Route

This guide uses the raw `data/credit_card_transactions.csv` file and builds an Excel analysis for the project’s fraud questions. The dataset has no product, returns, or discount fields, so the PivotTables focus on fraud by month, country, channel, and transaction hour.

## 1. Import and clean with Power Query

1. In Excel, choose **Data > Get Data > From File > From Text/CSV**.
2. Select `data\credit_card_transactions.csv`, then choose **Transform Data**.
3. In Power Query, rename the source query `RawSource` and set types:
   - `transaction_id`, `card_id`, `country`, `channel`, `merchant_id`: **Text**
   - `transaction_timestamp`: **Date/Time**
   - `amount`: **Decimal Number**
   - `is_fraud`: **Whole Number**
4. Create a duplicate audit query: right-click `RawSource` > **Reference**; rename the reference `DuplicatesReview`; select all columns, then choose **Home > Keep Rows > Keep Duplicates**. This retains repeated full-row records for inspection.
5. Create a second **Reference** from `RawSource` and name it `TransactionsClean`. In this query, select all columns and choose **Home > Remove Rows > Remove Duplicates**. This removes exact duplicate rows and keeps one copy. Keep `RawSource` unchanged so both audit and clean queries continue to use the original rows. Do not remove duplicates using only `transaction_id` without checking the records; this project’s cleaning rule removes exact duplicate rows.
6. Clean text fields in `TransactionsClean`: select `card_id`, `country`, `channel`, and `merchant_id`, then choose **Transform > Format > Trim** and **Transform > Format > Clean**. Keep the ID fields as text and do not replace IDs or change their case.
7. Check `transaction_timestamp` and `amount` for errors. To preserve an audit trail, create an **ErrorReview** reference from `RawSource`, select the required columns, then choose **Home > Keep Rows > Keep Errors**. In `TransactionsClean`, choose **Transform > Replace Errors** and replace errors in required fields with `null`, then filter out rows with null `transaction_id`, `transaction_timestamp`, `amount`, or `is_fraud`. Do not replace missing amounts with zero or invalid fraud labels with `0`.
8. Add helper columns to the clean query using **Add Column > Custom Column**:
   - `Transaction Date`: `Date.From([transaction_timestamp])`
   - `Transaction Month`: `Date.StartOfMonth(Date.From([transaction_timestamp]))`
   - `Transaction Hour`: `Time.Hour(Time.From([transaction_timestamp]))`
   - `Fraud Status`: `if [is_fraud] = 1 then "Fraud" else if [is_fraud] = 0 then "Legitimate" else "Unknown"`

   Set `Transaction Date` and `Transaction Month` to **Date**, `Transaction Hour` and `is_fraud` to **Whole Number**, and `Fraud Status` to **Text**.
9. Choose **Home > Close & Load To... > Table > New worksheet** for `TransactionsClean`. Name the resulting Excel table `TransactionsClean` using **Table Design > Table Name**.
10. Load `DuplicatesReview` and `ErrorReview` to separate audit sheets or choose **Only Create Connection** if you only need to inspect them in Power Query. Keep `RawSource` as **Only Create Connection** and do not use audit queries as PivotTable sources.

The provided source has 12,383 rows; exact duplicate removal should remove 18 rows, leaving 12,365 transactions. The current source has no missing required values or invalid timestamps, but keep the error and duplicate review steps so any future source issues remain visible.

## 2. Build PivotTables for the analysis questions

For each PivotTable, select a cell in `TransactionsClean` and choose **Insert > PivotTable > From Table/Range > New Worksheet**. Use the same `TransactionsClean` table as the source for every PivotTable so slicers can be connected to all of them.

| Question | Rows / Axis | Values | Recommended visual |
| --- | --- | --- | --- |
| How does labelled fraud change by month? | `Transaction Month` | Count of `transaction_id`; Sum of `is_fraud`; Average of `is_fraud` | Line chart using Sum of `is_fraud`; format Average of `is_fraud` as percent if shown |
| Which countries have the most fraud? | `country` | Sum of `is_fraud`; Count of `transaction_id`; Average of `is_fraud` | Sorted bar chart using Sum of `is_fraud` |
| Which transaction channels have the most fraud? | `channel` | Sum of `is_fraud`; Count of `transaction_id`; Average of `is_fraud` | Sorted bar chart using Sum of `is_fraud` |
| At what hours are fraud counts highest? | `Transaction Hour` (0–23) | Sum of `is_fraud`; Count of `transaction_id`; Average of `is_fraud` | Column chart using Sum of `is_fraud` |

Because `is_fraud` is 1 for fraud and 0 for legitimate, its **Sum** is the fraud transaction count and its **Average** is fraud prevalence within the PivotTable group. Rename the value captions to `Fraud Transactions` and `Fraud Prevalence` so the charts are understandable.

## 3. Assemble the dashboard sheet

1. Add a worksheet named `Dashboard`.
2. Add a title and four KPI cells or cards: total transactions, fraud transactions, fraud prevalence, and total transaction amount.
3. Copy the four PivotCharts for monthly trend, country, channel, and hour onto the dashboard. Use clear chart titles and avoid 3D charts.
4. Select a PivotTable and choose **PivotTable Analyze > Insert Slicer**. Add slicers for `country`, `channel`, and `Fraud Status`.
5. Add a date timeline with **PivotTable Analyze > Insert Timeline** and select `Transaction Date`.
6. Select each slicer and choose **Slicer > Report Connections** (or **PivotTable Connections**); select each timeline and choose **Timeline > Report Connections**. Select every PivotTable and confirm the filters update all four charts.
7. Use a consistent layout: KPI cards across the top, monthly trend below, then country/channel/hour charts. Add a small caption such as “Synthetic labelled transactions; not real bank data.”

## 4. Formula checks

Enter these formulas in the dashboard or a separate `Checks` worksheet. They use the Excel table name `TransactionsClean`; if your Excel locale uses semicolons, replace formula argument commas with semicolons.

| Check | Formula | Expected result |
| --- | --- | ---: |
| Total transactions | `=COUNTA(TransactionsClean[transaction_id])` | 12,365 |
| Fraud transactions | `=SUM(TransactionsClean[is_fraud])` | 525 |
| Legitimate transactions | `=COUNTIF(TransactionsClean[is_fraud],0)` | 11,840 |
| Fraud prevalence | `=IFERROR(SUM(TransactionsClean[is_fraud])/COUNTA(TransactionsClean[transaction_id]),0)` | 4.25% |
| Total transaction amount | `=SUM(TransactionsClean[amount])` | 2,571,648.45 |
| Average transaction amount | `=AVERAGE(TransactionsClean[amount])` | 207.98 |
| Fraud transaction amount | `=SUMIFS(TransactionsClean[amount],TransactionsClean[is_fraud],1)` | 1,339,831.45 |
| Average fraud amount | `=IFERROR(AVERAGEIFS(TransactionsClean[amount],TransactionsClean[is_fraud],1),0)` | 2,552.06 |
| Count balance | `=COUNTA(TransactionsClean[transaction_id])-SUM(TransactionsClean[is_fraud])-COUNTIF(TransactionsClean[is_fraud],0)` | 0 |

Format fraud prevalence as a percentage with two decimals, counts as whole numbers, and amounts with two decimals. These expected values are checks for the unfiltered cleaned dataset; PivotTable totals will change when slicers are active.
