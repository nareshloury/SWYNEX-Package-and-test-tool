# Task 04 Report — Package and Test Tool

**Programme:** SWYNEX Python Developer Internship  
**Project:** Simulated invoice processing  
**Task:** Package and test tool

## 1. Objective
Package the invoice-processing utility as a reusable Python package, provide a command-line interface (CLI), and test normal, empty, duplicate and invalid-record behaviour.

## 2. Inputs and workflow
The supplied fictional `practice-data.csv` is preserved unchanged in `input/` and contains 160 invoice records with six fields. The source data dictionary is retained in `docs/`. Task 3 outputs available for this workflow are customer-level aggregates rather than row-level invoice records; they are retained in `docs/` as baseline reference files. The Task 4 row-level practice input is therefore used for the packaged tool run.

Workflow: original CSV → CLI → field validation → duplicate detection → accepted/rejected CSVs + JSON summary + log.

## 3. Package and CLI
The `invoice_tool` package contains processing logic (`core.py`), CLI (`cli.py`) and module entry point (`__main__.py`). `pyproject.toml` defines install metadata and the `invoice-tool` console command. The package uses Python standard library only.

CLI example:
```bash
python -m invoice_tool --input input/practice-data.csv \
  --output output/accepted-invoices.csv \
  --rejected output/rejected-invoices.csv \
  --summary output/run-summary.json --log output/tool.log
```

## 4. Validation and duplicate policy
Required columns and nonblank values are checked. Date uses ISO format; quantity must be a positive whole number; unit price must be finite and non-negative; tax rate must be 0–100 percent. Calculations use `Decimal`, with two-decimal `ROUND_HALF_UP`. The first valid occurrence of an invoice ID is accepted; later valid duplicates are rejected with line number and reason. Invalid rows do not reserve an ID. No missing values are silently replaced.

## 5. Recorded normal run
The supplied 160-row dataset completed with **160 accepted, 0 rejected, and 0 duplicates**. The accepted output preserves the six input fields and adds `subtotal`, `tax_amount`, and `invoice_total`. The rejected output is still created with its header so the workflow is consistent.

## 6. Validation evidence
Seven automated unit tests passed. The suite covers: normal invoice calculation; header-only empty CSV; duplicate invoice ID; invalid quantity; missing input file; and CLI help. Additional CLI runs were captured for normal, empty, duplicate and constraint-violation synthetic inputs. Expected-versus-observed outcomes are recorded in `output/completed-validation-template.csv`; raw evidence is under `evidence/`.

## 7. Limitations
This is a local educational simulation using fictional data. It is not production accounting software and does not connect to real accounts or external services. Currency is unspecified in the data dictionary, so no currency symbol is inferred. Authentication, database persistence, web hosting and concurrency are outside scope.

## 8. Conclusion
The packaged CLI tool processes the supplied invoice CSV, separates accepted and rejected records, identifies duplicates, documents its assumptions, and provides repeatable automated test evidence for the Task 04 acceptance criteria.
