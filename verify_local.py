"""Independent standard-library reference implementation; no Fabric dependency."""
import csv
import json
import re
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "data" / "retail_sales.csv"
CENT = Decimal("0.01")

def compute(path=CSV_PATH):
    with path.open(newline="", encoding="utf-8") as f:
        rows = [{k: (v or "").strip() for k, v in row.items()}
                for row in csv.DictReader(f)]
    assert all(r["source_row_id"] for r in rows)
    assert len({r["source_row_id"] for r in rows}) == len(rows)
    frequencies = Counter(r["order_line_id"] for r in rows)
    good, rejected = [], {}
    for r in rows:
        reasons = []
        line = r["order_line_id"]
        if not line:
            reasons.append("MISSING_ORDER_LINE_ID")
        elif frequencies[line] > 1:
            reasons.append("DUPLICATE_ORDER_LINE_ID")
        try:
            order_date = date.fromisoformat(r["order_date"])
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", r["order_date"]):
                raise ValueError("noncanonical date")
        except ValueError:
            reasons.append("INVALID_ORDER_DATE")
            order_date = None
        if not r["region"]:
            reasons.append("MISSING_REGION")
        if not r["category"]:
            reasons.append("MISSING_CATEGORY")
        quantity = int(r["quantity"]) if re.fullmatch(r"[0-9]{1,6}", r["quantity"]) else 0
        if quantity <= 0:
            reasons.append("INVALID_QUANTITY")
        price = Decimal(r["unit_price_sar"]) if re.fullmatch(r"[0-9]{1,10}(\.[0-9]{1,2})?", r["unit_price_sar"]) else Decimal(0)
        if price <= 0:
            reasons.append("INVALID_UNIT_PRICE")
        if reasons:
            rejected[r["source_row_id"]] = reasons
            continue
        good.append((order_date.strftime("%Y-%m"), r["region"], quantity, (price * quantity).quantize(CENT)))
    totals = defaultdict(lambda: [0, 0, Decimal(0)])
    for month, region, qty, revenue in good:
        t = totals[month, region]
        t[0] += 1
        t[1] += qty
        t[2] += revenue
    assert len(rows) == len(good) + len(rejected)
    return {
        "source_rows": len(rows),
        "accepted_rows": len(good),
        "rejected_rows": len(rejected),
        "accepted_units": sum(x[2] for x in good),
        "total_revenue_sar": str(sum((x[3] for x in good), Decimal(0)).quantize(CENT)),
        "reject_reasons": rejected,
        "gold": [{"year_month": m, "region": r, "sales_lines": n,
                  "units_sold": u, "revenue_sar": str(v.quantize(CENT))}
                 for (m, r), (n, u, v) in sorted(totals.items())],
    }

if __name__ == "__main__":
    result = compute()
    expected = json.loads((ROOT / "expected" / "expected_results.json").read_text(encoding="utf-8"))
    assert result == expected, f"Unexpected fixture results:\n{json.dumps(result, indent=2)}"
    assert result["source_rows"] == 22 and result["accepted_rows"] == 16 and result["rejected_rows"] == 6
    assert len(result["gold"]) == 8
    assert result["total_revenue_sar"] == "6227.59"
    print(json.dumps(result, indent=2))
    print("PASS: row reconciliation, reject reasons, monthly regional totals and revenue.")
