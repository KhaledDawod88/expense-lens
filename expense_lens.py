#!/usr/bin/env python3
"""Expense Lens - monthly expense insights from your own invoice emails.

Local-first by design: you export your own invoice emails (Gmail Takeout
mbox, or a CSV you curate), drop them in ./inbox_export/ (git-ignored),
and Expense Lens extracts amounts and vendors, aggregates by month and
category, and renders a summary CSV plus an SVG chart.

Nothing is uploaded anywhere. No credentials are needed or stored.

Usage:
    python3 expense_lens.py --demo   # run on samples/sample_invoices.csv
    python3 expense_lens.py          # parse inbox_export/*.mbox and *.csv

CSV columns: date,vendor,subject,amount,currency,category
"""
import csv, datetime, html, os, re, sys

AMOUNT_RE = re.compile(r"(?:EGP|USD|EUR|\$|E\u00a3|LE)\s?([0-9][0-9,]*(?:\.\d{1,2})?)", re.I)
CATEGORY_HINTS = {
    "Software": ("subscription", "license", "saas", "github", "notion", "adobe"),
    "Cloud": ("aws", "cloud", "hosting", "vps", "domain"),
    "Telecom": ("vodafone", "orange", "etisalat", "we ", "internet", "mobile"),
    "Food": ("restaurant", "grocery", "talabat", "elmenus", "coffee"),
    "Transport": ("uber", "careem", "fuel", "metro", "swvl"),
}


def categorize(text):
    t = text.lower()
    for cat, hints in CATEGORY_HINTS.items():
        if any(h in t for h in hints):
            return cat
    return "Other"


def parse_csv(path):
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            yield {"date": row["date"], "vendor": row["vendor"],
                   "amount": float(row["amount"]), "category": row.get("category") or categorize(row["subject"])}


def parse_mbox(path):
    import mailbox
    for msg in mailbox.mbox(path):
        subj = msg.get("Subject", "")
        vendor = re.sub(r"<.*>", "", msg.get("From", "")).strip()
        date = msg.get("Date", "")[:16]
        body = msg.get_payload(decode=True)
        text = body.decode("utf-8", "ignore") if isinstance(body, bytes) else str(body or "")
        m = AMOUNT_RE.search(text)
        if m:
            yield {"date": date, "vendor": vendor, "amount": float(m.group(1).replace(",", "")),
                   "category": categorize(subj + " " + text[:200])}


def collect():
    rows = []
    d = "inbox_export"
    for fn in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        p = os.path.join(d, fn)
        if fn.endswith(".csv"):
            rows += list(parse_csv(p))
        elif fn.endswith(".mbox"):
            rows += list(parse_mbox(p))
    return rows


def summarize(rows):
    by = {}
    for r in rows:
        month = r["date"][:7]
        by.setdefault(month, {}).setdefault(r["category"], 0.0)
        by[month][r["category"]] += r["amount"]
    return by


def svg_chart(by):
    months = sorted(by)
    cats = sorted({c for m in by.values() for c in m})
    maxv = max((v for m in by.values() for v in m.values()), default=1)
    palette = ["#22d3ee", "#818cf8", "#34d399", "#fbbf24", "#f472b6", "#a3e635"]
    W, H, base = 1000, 560, 470
    group_w, bar_w = (W - 120) // max(len(months), 1), 26
    bars = []
    for gi, month in enumerate(months):
        x0 = 70 + gi * group_w
        for ci, cat in enumerate(cats):
            v = by[month].get(cat, 0)
            h = int(340 * v / maxv)
            x = x0 + ci * (bar_w + 4)
            bars.append(f'<rect x="{x}" y="{base-h}" width="{bar_w}" height="{h}" rx="5" fill="{palette[ci % len(palette)]}"><title>{cat}: {v:.0f} EGP</title></rect>')
        bars.append(f'<text x="{x0 + 30}" y="{base+28}" fill="#cbd5e1" font-size="18" text-anchor="middle">{month}</text>')
    legend = "".join(f'<rect x="{70+i*150}" y="90" width="18" height="18" rx="4" fill="{palette[i % len(palette)]}"/>'
                     f'<text x="{94+i*150}" y="105" fill="#e2e8f0" font-size="16">{html.escape(c)}</text>' for i, c in enumerate(cats))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Inter,Segoe UI,Arial,sans-serif">
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0f172a"/><stop offset="1" stop-color="#1e293b"/></linearGradient></defs>
<rect width="{W}" height="{H}" rx="24" fill="url(#bg)"/>
<text x="70" y="52" fill="#f8fafc" font-size="28" font-weight="bold">Expense Lens - monthly spending by category</text>
{legend}
<line x1="60" y1="{base}" x2="{W-40}" y2="{base}" stroke="#475569" stroke-width="2"/>
{''.join(bars)}
<text x="70" y="{H-20}" fill="#64748b" font-size="14">Parsed locally from your own exported invoice emails - nothing leaves your machine</text>
</svg>'''


def main():
    demo = "--demo" in sys.argv
    rows = list(parse_csv("samples/sample_invoices.csv")) if demo else collect()
    if not rows:
        sys.exit("No invoices found. Export your invoice emails into inbox_export/ or try --demo.")
    by = summarize(rows)
    os.makedirs("docs", exist_ok=True)
    months = sorted(by)
    out = f"docs/monthly_summary_{months[-1]}.csv"
    cats = sorted({c for m in by.values() for c in m})
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["month"] + cats + ["total"])
        for m in months:
            w.writerow([m] + [f"{by[m].get(c, 0):.2f}" for c in cats] + [f"{sum(by[m].values()):.2f}"])
    with open("docs/spending_chart.svg", "w") as f:
        f.write(svg_chart(by))
    for m in months:
        print(m, " ".join(f"{c}={by[m].get(c,0):.0f}" for c in cats))
    print(f"Wrote {out} and docs/spending_chart.svg")


if __name__ == "__main__":
    main()
