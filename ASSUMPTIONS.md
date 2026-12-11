# Assumptions and decisions — Task 04

1. The six source column names are retained exactly as supplied: `invoice_id`, `date`, `customer_code`, `quantity`, `unit_price`, `tax_rate`.
2. `date` must be ISO `YYYY-MM-DD`.
3. `quantity` is a positive whole number; `unit_price` is finite and non-negative; `tax_rate` is a percentage in the inclusive range 0–100.
4. Monetary values use `Decimal`; tax and total are rounded to two decimal places with `ROUND_HALF_UP`.
5. The first valid row for an invoice ID is retained. Later valid rows with that ID are rejected. Invalid rows do not reserve invoice IDs.
6. Blank required values are rejected; no missing value is silently filled.
7. A header-only CSV is a valid empty dataset; a zero-byte file or missing required header is an input error.
8. The prior Task 3 artifacts supplied in this conversation are customer-level aggregate reports, not a row-level invoice source. The Task 4 tool therefore processes the Task 4 supplied row-level `practice-data.csv`; Task 3 summaries are retained in `docs/` as baseline/reference artifacts.
9. The data dictionary does not specify currency. The tool does not infer one.
10. All additional edge-case files are synthetic and clearly labelled.
