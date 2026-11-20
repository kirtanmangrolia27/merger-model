import argparse
import pandas as pd
from merger.model import load, run, sensitivity

p = argparse.ArgumentParser(); p.add_argument("--config", default="config/deal.json"); a = p.parse_args()
d = load(a.config)
r = run(d)
print(d["deal"])
for k, v in r["summary"].items():
    print(f"  {k:40s} {v:12,.2f}" if abs(v) >= 1 else f"  {k:40s} {v:12.1%}")
print("\n" + r["eps"].round(3).to_string())
s1 = sensitivity(d, [0.1, 0.2, 0.3, 0.4, 0.5], [0.0, 0.25, 0.5, 0.75, 1.0], year=1)
s3 = sensitivity(d, [0.1, 0.2, 0.3, 0.4, 0.5], [0.0, 0.25, 0.5, 0.75, 1.0], year=3)
print("\nYear 1 accretion %\n" + (s1 * 100).round(1).to_string())
print("\nYear 3 accretion %\n" + (s3 * 100).round(1).to_string())
with pd.ExcelWriter("output/merger_model.xlsx", engine="openpyxl") as xw:
    pd.Series(r["summary"]).to_frame("Value").to_excel(xw, sheet_name="Deal summary")
    r["eps"].to_excel(xw, sheet_name="Accretion-dilution")
    s1.to_excel(xw, sheet_name="Sens Y1 premium x stock")
    s3.to_excel(xw, sheet_name="Sens Y3 premium x stock")
    for ws in xw.book.worksheets:
        ws.column_dimensions["A"].width = 46
        for row in ws.iter_rows(min_row=2):
            for c in row[1:]:
                if isinstance(c.value, float):
                    c.number_format = "0.0%" if abs(c.value) < 1 else "#,##0.00"
print("\nWrote output/merger_model.xlsx")
