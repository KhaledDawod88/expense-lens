# Expense Lens

Monthly expense insights from your own exported invoice emails. Local-first: your export stays on your machine, nothing is uploaded, and no credentials are needed or stored.

## What it does

1. You export your own invoice emails - Gmail Takeout (`.mbox`) or a curated CSV - into `inbox_export/` (git-ignored on purpose).
2. `expense_lens.py` extracts amounts and vendors, categorizes spending (software, cloud, telecom, food, transport), and aggregates by month.
3. Outputs a monthly summary CSV and an SVG chart of spending by category.

![Spending by category](docs/spending_chart.svg)

## Quickstart

```bash
python3 expense_lens.py --demo   # run on the bundled sample data
python3 expense_lens.py          # parse inbox_export/*.mbox and *.csv
```

Python 3 standard library only.

## Getting your export (Gmail)

1. Go to Google Takeout, select Mail, filter with the label/search `invoice OR receipt`.
2. Download the `.mbox`, drop it into `inbox_export/`.
3. Run the script. The `inbox_export/` folder is in `.gitignore` so it can never be committed by accident.

## Files

| File | Purpose |
|------|---------|
| `expense_lens.py` | mbox/CSV parser, amount extractor, categorizer, SVG chart renderer. |
| `samples/sample_invoices.csv` | Synthetic sample data for `--demo`. |
| `docs/monthly_summary_2026-11.csv` | Sample monthly summary (generated). |
| `docs/spending_chart.svg` | Sample chart (generated). |
| `.gitignore` | Keeps your private exports out of git. |

Free tools only: Python stdlib and your own data. No bank connections, no third-party analytics, no cloud.
