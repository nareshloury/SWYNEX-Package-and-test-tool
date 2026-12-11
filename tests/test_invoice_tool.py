import csv
import json
import io
from contextlib import redirect_stderr
import tempfile
import unittest
from pathlib import Path
from invoice_tool.core import InputError, process_csv
from invoice_tool.cli import main

FIELDS = "invoice_id,date,customer_code,quantity,unit_price,tax_rate\n"
class InvoiceToolTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
    def tearDown(self): self.tmp.cleanup()
    def run_file(self, content):
        src = self.root / "input.csv"; src.write_text(content, encoding="utf-8")
        out, rej, summ, log = [self.root / n for n in ("accepted.csv", "rejected.csv", "summary.json", "tool.log")]
        result = process_csv(src, out, rej, summ, log)
        with out.open(encoding="utf-8", newline="") as f:
            accepted = list(csv.DictReader(f))
        with rej.open(encoding="utf-8", newline="") as f:
            rejected = list(csv.DictReader(f))
        return result, accepted, rejected
    def test_normal_single_invoice(self):
        r, accepted, rejected = self.run_file(FIELDS + "A1,2026-01-01,C1,2,100,10\n")
        self.assertEqual((r["accepted"], r["rejected"]), (1, 0))
        self.assertEqual(accepted[0]["invoice_total"], "220.00")
        self.assertEqual(rejected, [])
    def test_header_only_empty_input(self):
        r, accepted, rejected = self.run_file(FIELDS)
        self.assertEqual(r["accepted"], 0); self.assertEqual(r["rejected"], 0)
        self.assertEqual(accepted, []); self.assertEqual(rejected, [])
    def test_duplicate_id_keeps_first_valid_record(self):
        content = FIELDS + "D1,2026-01-01,C1,1,10,0\nD1,2026-01-02,C2,2,20,0\n"
        r, accepted, rejected = self.run_file(content)
        self.assertEqual(r["accepted"], 1); self.assertEqual(r["duplicates"], 1)
        self.assertIn("duplicate invoice_id", rejected[0]["reason"])
    def test_invalid_quantity_rejected(self):
        r, accepted, rejected = self.run_file(FIELDS + "Q1,2026-01-01,C1,0,10,0\n")
        self.assertEqual(r["accepted"], 0); self.assertEqual(r["rejected"], 1)
        self.assertIn("positive whole number", rejected[0]["reason"])
    def test_missing_input_file(self):
        with self.assertRaises(InputError):
            process_csv(self.root/"missing.csv", self.root/"a.csv", self.root/"r.csv", self.root/"s.json", self.root/"x.log")
    def test_cli_missing_input_returns_exit_code_2(self):
        err = io.StringIO()
        with redirect_stderr(err):
            code = main(["--input", str(self.root/"missing.csv")])
        self.assertEqual(code, 2)
        self.assertIn("Input file not found", err.getvalue())
    def test_cli_help(self):
        with self.assertRaises(SystemExit) as cm: main(["--help"])
        self.assertEqual(cm.exception.code, 0)

if __name__ == "__main__": unittest.main(verbosity=2)
