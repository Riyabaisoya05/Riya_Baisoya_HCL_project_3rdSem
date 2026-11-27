# Power BI Dashboard Guide

## P12 — Load and model the clean CSVs

Use the five star-schema CSVs in `data/clean`. Do not load the raw transaction CSV or the duplicate-review CSV into this model; the fact table is already the transaction-level table for this star schema.

### Load the tables
1. Open Power BI Desktop and choose **Home > Get data > Text/CSV**.
2. Browse to the project’s `data\clean` folder and select `fact_transaction.csv`.
3. In the preview, choose **Transform Data**.
4. In Power Query, confirm the query name is `fact_transaction` and set these data types:
   - `transaction_key`, `date_key`, `card_key`, `merchant_key`, `channel_key`, `location_key`, `is_fraud`: **Whole number**
   - `transaction_id`: **Text**
   - `transaction_timestamp`: **Date/Time**
   - `amount`: **Decimal number**
5. Repeat **Home > New source > Text/CSV** in Power Query for `dim_date.csv`, `dim_card.csv`, `dim_merchant.csv`, `dim_channel.csv`, and `dim_location.csv`. Keep the query names matching their file names.
6. Set each dimension’s `*_key` column to **Whole number**. Set `dim_date[date_value]` to **Date**; set `card_id`, `merchant_id`, `channel_name`, and `country` to **Text**. Set `dim_date[day]`, `[month]`, and `[year]` to **Whole number**.
7. To use a readable fraud-status slicer and chart legend, select `fact_transaction[is_fraud]`, choose **Add Column > Conditional Column**, and create `Fraud Status`: `is_fraud` **is equal to** `1` → `Fraud`; add a second condition `is_fraud` **is equal to** `0` → `Legitimate`; set **Else** to `Unknown`. Set the new column to **Text**.
8. Choose **Home > Close & Apply**.

### Create the star-schema relationships
1. Open **Model view**.
2. Create each relationship by dragging the dimension key onto the matching foreign key in `fact_transaction`:

   | One side (dimension) | Many side (fact) |
   | --- | --- |
   | `dim_date[date_key]` | `fact_transaction[date_key]` |
   | `dim_card[card_key]` | `fact_transaction[card_key]` |
   | `dim_merchant[merchant_key]` | `fact_transaction[merchant_key]` |
   | `dim_channel[channel_key]` | `fact_transaction[channel_key]` |
   | `dim_location[location_key]` | `fact_transaction[location_key]` |

3. For each relationship, confirm **One-to-many (1:*)**, **Active**, and **Single** cross-filter direction from the dimension to the fact, then select **OK**. The dimension key must be on the `1` side.
4. Keep dimensions connected through the fact table; do not create dimension-to-dimension relationships.

### Mark the date table
1. In **Model view** or **Data view**, select the `dim_date` table.
2. On the ribbon, choose **Table tools > Mark as date table > Mark as date table**.
3. Select `date_value` as the date column and confirm.

`dim_date[date_value]` contains one unique, nonblank row for every date from 2025-01-01 to 2025-03-31, so it can be marked as the date table. Use this date column for date slicers and time-based visuals.

## P12 — KPI measures

Create these measures on the `fact_transaction` table (**right-click the table in the Fields pane > New measure**) or paste them from [`measures.dax`](./measures.dax). They match the four dashboard KPIs and only use columns present in the clean fact CSV.

| Measure | One-line explanation | Suggested format |
| --- | --- | --- |
| Transactions | Counts fact rows, with all current slicers and dimension filters applied. | Whole number |
| Fraud Transactions | Counts rows labelled `is_fraud = 1` in the current filter context. | Whole number |
| Fraud Prevalence % | Divides labelled fraud transactions by all filtered transactions. | Percentage, 2 decimals |
| Total Transaction Amount | Sums `amount` for the filtered transactions. | Decimal number, 2 decimals |

The clean fact table contains ground-truth `is_fraud` labels, not rule-generated flags. Flag counts, precision, and recall require a separate table with an `is_flagged` column; those measures are intentionally not defined for this model.

## P13 — Three-page report layout

This credit-card fraud dataset has no product, return, or discount fields. To keep the report grounded in available data, use the requested overview, region/product, and returns/discounts page pattern as **Fraud Overview**, **Country & Channel**, and **Card Detail & Fraud Review**.

### Page 1 — Fraud Overview
- **Cards — “How much activity and labelled fraud is in scope?”** Use `Transactions`, `Fraud Transactions`, `Fraud Prevalence %`, and `Total Transaction Amount`.
- **Line chart — “How does labelled fraud change over time?”** Axis: `dim_date[date_value]`; values: `Fraud Transactions`. Use a continuous date axis.
- **Clustered column chart — “How does fraud compare with legitimate volume?”** Axis: `dim_date[year]` followed by `dim_date[month]`; legend: `Fraud Status`; value: `Transactions`. Enable drill-down to move between year and month.
- **Slicers:** `dim_date[date_value]`, `dim_location[country]`, `dim_channel[channel_name]`, and `Fraud Status`. Sync these across report pages.

If the CSVs have already been applied, choose **Home > Transform data** to add `Fraud Status` in Power Query, then select **Close & Apply**.

### Page 2 — Country & Channel
- **Bar chart — “Which countries have the most labelled fraud?”** Axis: `dim_location[country]`; value: `Fraud Transactions`; sort descending.
- **Bar chart — “Which channels have the most labelled fraud?”** Axis: `dim_channel[channel_name]`; value: `Fraud Transactions`; sort descending.
- **Matrix — “Where is fraud prevalence highest?”** Rows: country; columns: channel; values: `Fraud Transactions` and `Fraud Prevalence %`. Use conditional formatting on prevalence.
- **Transaction table — “Which records make up this result?”** Include `transaction_id`, `dim_card[card_id]`, `transaction_timestamp`, `amount`, country, channel, and `Fraud Status`. This table is the source for card drill-through.
- **Slicers:** synced date and Fraud Status slicers; optionally add country and channel slicers if the matrix should be narrowed interactively.

### Page 3 — Card Detail & Fraud Review
- **Drill-through target:** card ID. Add `dim_card[card_id]` to the page’s **Drill-through** field well and turn **Keep all filters** on.
- **Cards — “What is this card’s activity?”** Use `Transactions`, `Fraud Transactions`, and `Total Transaction Amount`; the drill-through filter scopes them to one card.
- **Line chart — “When did this card transact?”** Axis: `dim_date[date_value]`; values: `Transactions`. Use `amount` as a tooltip or a second visual rather than mixing scales.
- **Transaction table — “Which transactions were labelled fraud?”** Include date/time, transaction ID, amount, country, channel, and Fraud Status; filter the table to `Fraud`.
- Add a **Back** button using **Insert > Buttons > Back**.

To use the drill-through, right-click a `card_id` value in the Page 2 transaction table and choose **Drill through > Card Detail & Fraud Review**.

### Formatting for readability
- Use a restrained navy/slate canvas, white or light-gray text, and one accent color for neutral totals.
- Keep status colors consistent: use coral/red for **Fraud** and teal/blue for **Legitimate**; pair color with text, labels, or icons so meaning is not conveyed by color alone.
- Use high-contrast labels, readable axis text, descriptive titles, and data labels only where they reduce guesswork.
- Format counts as whole numbers, prevalence as a percentage with two decimals, and amounts with two decimals. Do not apply a currency symbol unless the dataset’s currency is defined.
- Keep slicer placement, spacing, and typography consistent across all three pages; avoid 3D visuals and excessive gridlines.

## Cautions
These visuals describe synthetic ground-truth labels, not a production fraud model. The clean star-schema files do not contain rule flags, velocity counts, or triggered-rule details; flagged-transaction and rule-performance analysis requires a separate rule-output table related to the fact table by transaction key.

Do not treat a fraud label as an operational decision or a rule flag as proof of fraud.
