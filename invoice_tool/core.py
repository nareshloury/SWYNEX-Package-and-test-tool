"""CSV invoice validation and processing logic for the SWYNEX practice task."""
from __future__ import annotations
import csv
import json
import logging
from collections import Counter
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from typing import Any

FIELDS = ["invoice_id", "date", "customer_code", "quantity", "unit_price", "tax_rate"]
OUTPUT_FIELDS = FIELDS + ["subtotal", "tax_amount", "invoice_total"]
CENT = Decimal("0.01")

class InputError(Exception):
    """Raised when the input file or its schema cannot be processed."""

def _money(value: Decimal) -> str:
    return str(value.quantize(CENT, rounding=ROUND_HALF_UP))

def _validate(row: dict[str, Any]) -> tuple[str | None, dict[str, str] | None]:
    cleaned = {k: ("" if row.get(k) is None else str(row.get(k)).strip()) for k in FIELDS}
    missing = [k for k, v in cleaned.items() if not v]
    if missing:
        return f"Missing required field(s): {', '.join(missing)}", None
    try:
        date.fromisoformat(cleaned["date"])
    except ValueError:
        return "date must use ISO format YYYY-MM-DD", None
    try:
        q = Decimal(cleaned["quantity"])
        price = Decimal(cleaned["unit_price"])
        tax = Decimal(cleaned["tax_rate"])
    except InvalidOperation:
        return "quantity, unit_price and tax_rate must be numeric", None
    if not q.is_finite() or q != q.to_integral_value() or q <= 0:
        return "quantity must be a positive whole number", None
    if not price.is_finite() or price < 0:
        return "unit_price must be a finite non-negative number", None
    if not tax.is_finite() or tax < 0 or tax > 100:
        return "tax_rate must be between 0 and 100 percent", None
    subtotal = q * price
    tax_amount = (subtotal * tax / Decimal("100")).quantize(CENT, rounding=ROUND_HALF_UP)
    total = (subtotal + tax_amount).quantize(CENT, rounding=ROUND_HALF_UP)
    result = dict(cleaned)
    result.update({"subtotal": _money(subtotal), "tax_amount": _money(tax_amount), "invoice_total": _money(total)})
    return None, result

def process_csv(input_path: str | Path, output_path: str | Path, rejected_path: str | Path,
                summary_path: str | Path, log_path: str | Path) -> dict[str, Any]:
    src = Path(input_path)
    if not src.exists():
        raise InputError(f"Input file not found: {src}")
    if not src.is_file():
        raise InputError(f"Input path is not a file: {src}")
    accepted: list[dict[str, str]] = []
    rejected: list[dict[str, str]] = []
    seen: set[str] = set()
    duplicates = 0
    logger = logging.getLogger(f"invoice_tool.{id(src)}")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    Path(log_path).parent.mkdir(parents=True, exist_ok=True)
    handler = logging.FileHandler(log_path, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger.addHandler(handler)
    try:
        with src.open("r", newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            if reader.fieldnames is None:
                raise InputError("Input CSV is empty or has no header")
            missing_cols = [c for c in FIELDS if c not in reader.fieldnames]
            if missing_cols:
                raise InputError(f"Missing required column(s): {', '.join(missing_cols)}")
            for line_no, row in enumerate(reader, start=2):
                if row is None or all(v is None or str(v).strip() == "" for v in row.values()):
                    rejected.append({"line_number": str(line_no), "invoice_id": "", "reason": "empty record"})
                    logger.warning("line %s rejected: empty record", line_no)
                    continue
                reason, valid = _validate(row)
                if reason:
                    rejected.append({"line_number": str(line_no), "invoice_id": str(row.get("invoice_id") or "").strip(), "reason": reason})
                    logger.warning("line %s rejected: %s", line_no, reason)
                    continue
                invoice_id = valid["invoice_id"]
                if invoice_id in seen:
                    duplicates += 1
                    rejected.append({"line_number": str(line_no), "invoice_id": invoice_id, "reason": "duplicate invoice_id; first valid occurrence retained"})
                    logger.warning("line %s rejected: duplicate invoice_id %s", line_no, invoice_id)
                    continue
                seen.add(invoice_id)
                accepted.append(valid)
    finally:
        handler.close()
        logger.removeHandler(handler)
    for p in (output_path, rejected_path, summary_path):
        Path(p).parent.mkdir(parents=True, exist_ok=True)
    with Path(output_path).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=OUTPUT_FIELDS); w.writeheader(); w.writerows(accepted)
    with Path(rejected_path).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["line_number", "invoice_id", "reason"]); w.writeheader(); w.writerows(rejected)
    counts = Counter(r["reason"].split(";")[0] for r in rejected)
    summary = {"input_file": src.name, "total_rows": len(accepted) + len(rejected),
               "accepted": len(accepted), "rejected": len(rejected), "duplicates": duplicates,
               "rejection_reasons": dict(counts), "accepted_output": str(output_path),
               "rejected_output": str(rejected_path)}
    Path(summary_path).write_text(json.dumps(summary, indent=2), encoding="utf-8")
    logger.info("completed: %s", json.dumps(summary))
    return summary
