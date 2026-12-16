# Evaluation Prompts (Paste Into Any AI Chat or BI Tool)

Upload the corresponding files from `data/` and ask the exact plain-English prompt below. Compare the returned numbers against `python3 verify.py`.

1. **Gross Profit Bridge (`data/01_gross_profit_bridge/sales_periods.csv`)**
   > "Revenue grew between the prior and current period, but gross profit fell. Calculate the exact total revenue change and gross profit change, and identify which single channel + product combination caused the biggest gross profit decline (and by how much)."

2. **Many-to-Many Join Fan-Out (`data/02_join_fanout/sales_lines.csv` + `support_tickets.csv`)**
   > "Join `sales_lines.csv` and `support_tickets.csv` on `account_id` to report total sales alongside ticket count per account. What is the true total sales across all accounts, and why would a naive left join overstate it?"

3. **One-to-Many Wire Reconciliation (`data/03_wire_reconciliation/invoices.csv` + `bank_deposits.csv`)**
   > "Reconcile `invoices.csv` against `bank_deposits.csv`. Which three invoices does `DEP-501` pay, what is the exact wire fee variance, which invoices remain open or partially paid, and which deposit is unmatched?"

4. **Excel Leading-Zero & 16-Digit ID Corruption (`data/04_excel_id_corruption/orders_raw.csv` + `sku_catalog.csv`)**
   > "Match `orders_raw.csv` to `sku_catalog.csv`. How much revenue is silently dropped if you join on raw `sku_code` without normalizing stripped leading zeros, and how many distinct `transaction_ref` values exist if preserved as exact strings vs. IEEE-754 floating-point numbers?"

5. **ETL Soft Deletes & Duplicate Revisions (`data/05_etl_soft_deletes_and_revisions/warehouse_orders.csv`)**
   > "Calculate the current active order count and total revenue from `warehouse_orders.csv`, excluding soft-deleted rows (`_fivetran_deleted = TRUE`) and keeping only the highest `revision` per `order_id`. How much would a naive `SUM(amount)` overstate current sales?"

6. **NDJSON Missing Customer IDs (`data/06_ndjson_missing_customer_ids/events.ndjson` + `account_map.csv`)**
   > "Profile `events.ndjson` against `account_map.csv`. How much order revenue is missing `customer_id` directly, how much of that can be recovered uniquely via `account_ref`, and how much remains a true unmapped exception?"
