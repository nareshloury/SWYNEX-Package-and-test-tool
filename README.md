# SWYNEX Python Developer Internship — Task 04
## Package and Test Tool

A reusable Python CLI package that reads the supplied fictional invoice CSV, validates each row, detects duplicate invoice IDs, and writes accepted/rejected records plus a JSON summary and log.

### Requirements
- Python 3.10 or newer
- No third-party runtime dependencies (Python standard library only)

### Install as a local package
```bash
python -m pip install .
```
This installs the `invoice-tool` command. Alternatively, run from the project root without installing:
```bash
python -m invoice_tool --input input/practice-data.csv
```

### CLI usage
```bash
invoice-tool --input input/practice-data.csv \
  --output output/accepted-invoices.csv \
  --rejected output/rejected-invoices.csv \
  --summary output/run-summary.json \
  --log output/tool.log
```

Arguments:
- `--input` (required): source CSV file.
- `--output`: accepted records CSV (default `output/accepted-invoices.csv`).
- `--rejected`: rejected records and reasons (default `output/rejected-invoices.csv`).
- `--summary`: run summary JSON (default `output/run-summary.json`).
- `--log`: processing log (default `output/tool.log`).

Exit codes: `0` for a completed run (including a header-only CSV with zero records); `2` for missing/unreadable input or invalid CSV schema.

### Validation rules and duplicate policy
Required columns: `invoice_id`, `date`, `customer_code`, `quantity`, `unit_price`, `tax_rate`. Dates must be ISO `YYYY-MM-DD`; quantity must be a positive whole number; unit price must be finite and non-negative; tax rate must be between 0 and 100 percent. Required values cannot be blank. Money is calculated with `Decimal` and rounded to two decimal places using `ROUND_HALF_UP`.

The first **valid** occurrence of an `invoice_id` is accepted; later valid occurrences are rejected as duplicates. An invalid row does not reserve an ID. Empty lines are rejected with a reason. A header-only CSV is treated as an empty dataset and produces empty accepted/rejected files with a zero-count summary. A zero-byte file or missing header is an input error.

### Test and reproduce
```bash
python -m unittest discover -s tests -v
```
The suite covers a normal invoice and exact calculation, header-only empty input, duplicate IDs, invalid quantity, missing input file handling at core and CLI levels, and CLI help (7 tests). Captured evidence is in `evidence/`.

### Project layout
- `input/practice-data.csv` — unchanged supplied practice dataset (160 rows).
- `invoice_tool/` — reusable package and CLI entry point.
- `tests/` — automated unit tests.
- `examples/` — clearly labelled synthetic edge-case inputs.
- `output/` — accepted/rejected CSVs, summaries and logs from recorded runs.
- `docs/` — source data dictionary, original validation template and preceding Task 3 report outputs.
- `evidence/` — test and CLI run evidence.

### Assumptions and limitations
The supplied data is fictional practice data. `tax_rate` is interpreted as a percentage (for example, 15 means 15%). Currency is not specified, so no currency symbol is added. This is a local educational utility, not production accounting software; it has no database, authentication, network calls, tax filing, or real-account integration. Original input is preserved and outputs are written separately.
