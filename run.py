"""Run the merger model on config/deal.json: print the deal summary and accretion/dilution, export Excel and a chart.

python run.py [--config config/deal.json]
"""
import argparse

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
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

fig, ax = plt.subplots(1, 2, figsize=(11, 4))
acc = r["eps"].loc["Accretion / (dilution) %"] * 100
ax[0].bar(acc.index.astype(str), acc.values, color=["#C00000" if v < 0 else "#548235" for v in acc.values])
ax[0].axhline(0, color="black", lw=0.8)
ax[0].set_title("Pro forma EPS accretion / (dilution), base case"); ax[0].set_ylabel("% vs standalone EPS")
for i, v in enumerate(acc.values):
    ax[0].annotate(f"{v:+.1f}%", (i, v), ha="center", va="bottom" if v >= 0 else "top")
im = ax[1].imshow((s3 * 100).values, cmap="RdYlGn", vmin=-15, vmax=15, aspect="auto")
ax[1].set_xticks(range(len(s3.columns)), [c.replace(" stock", "") for c in s3.columns]); ax[1].set_xlabel("% of consideration in stock")
ax[1].set_yticks(range(len(s3.index)), list(s3.index)); ax[1].set_ylabel("Offer premium")
for (i, j), v in pd.DataFrame((s3 * 100).values).stack().items():
    ax[1].text(j, i, f"{v:.1f}", ha="center", va="center", fontsize=8)
ax[1].set_title("Year 3 accretion % (premium x stock mix)"); fig.colorbar(im, ax=ax[1], label="%")
fig.tight_layout(); fig.savefig("output/accretion_dilution.png", dpi=150)
print("\nWrote output/merger_model.xlsx and output/accretion_dilution.png")
