"""Merger model: purchase price, financing mix, purchase price allocation, pro forma EPS accretion/dilution.

Pro forma net income = acquirer NI + target NI
    + after-tax synergies - after-tax integration costs
    - after-tax interest on new debt - after-tax interest income lost on cash used
    + after-tax interest saved on refinanced target debt
    - after-tax amortization of new intangibles (from purchase price allocation)
    - after-tax amortization of financing fees
Pro forma shares = acquirer shares + new shares issued (stock portion / acquirer price).
"""
import copy
import json
from pathlib import Path

import pandas as pd


def load(path):
    return json.loads(Path(path).read_text())


def run(d: dict) -> dict:
    A, T = d["acquirer"], d["target"]
    t = A["tax_rate"]
    offer_px = T["share_price"] * (1 + d["offer_premium"])
    equity_purchase = offer_px * T["diluted_shares"]
    refi = T["net_debt"] if d["refinance_target_debt"] else 0.0
    mix = d["consideration"]
    assert abs(sum(mix.values()) - 1) < 1e-9, "consideration mix must sum to 100%"
    stock_val = equity_purchase * mix["stock"]
    new_shares = stock_val / A["share_price"]
    cash_used = equity_purchase * mix["cash_on_hand"] + d["transaction_fees"]
    new_debt = equity_purchase * mix["new_debt"] + refi
    if cash_used > A["cash"]:
        new_debt += cash_used - A["cash"]; cash_used = A["cash"]   # fund any cash shortfall with debt
    fin_fees = new_debt * d["financing_fees_pct_new_debt"]

    # purchase price allocation
    excess = equity_purchase - T["book_value_net_assets"]
    intangibles = max(excess, 0) * d["intangibles_pct_of_excess"]
    dtl = intangibles * t
    goodwill = excess - intangibles + dtl
    amort = intangibles / d["intangible_life_years"]

    rows = []
    for y in range(len(A["net_income"])):
        adj = {
            "Acquirer net income": A["net_income"][y],
            "Target net income": T["net_income"][y],
            "Synergies (after tax)": d["synergies_pretax"][y] * (1 - t),
            "Integration costs (after tax)": -d["integration_costs_pretax"][y] * (1 - t),
            "Interest on new debt (after tax)": -new_debt * d["interest_rate_new_debt"] * (1 - t),
            "Forgone interest on cash (after tax)": -cash_used * d["interest_rate_on_cash"] * (1 - t),
            "Interest saved on refinanced debt (after tax)": refi * d["target_debt_rate"] * (1 - t),
            "New intangible amortization (after tax)": -amort * (1 - t),
            "Financing fee amortization (after tax)": -fin_fees / d["financing_fee_amort_years"] * (1 - t),
        }
        pf_ni = sum(adj.values())
        sa_eps = A["net_income"][y] / A["diluted_shares"]
        pf_shares = A["diluted_shares"] + new_shares
        pf_eps = pf_ni / pf_shares
        # pre-tax synergies needed for EPS-neutral: solve (pf_ni_ex_syn + s(1-t)) / pf_shares = sa_eps
        ni_ex_syn = pf_ni - adj["Synergies (after tax)"]
        breakeven = max((sa_eps * pf_shares - ni_ex_syn) / (1 - t), 0.0)
        rows.append({**adj, "Pro forma net income": pf_ni, "Pro forma diluted shares": pf_shares,
                     "Standalone EPS": sa_eps, "Pro forma EPS": pf_eps,
                     "Accretion / (dilution) $": pf_eps - sa_eps, "Accretion / (dilution) %": pf_eps / sa_eps - 1,
                     "Pre-tax synergies to break even": breakeven})
    eps = pd.DataFrame(rows, index=[f"Year {i+1}" for i in range(len(rows))]).T

    ownership_target = new_shares / (A["diluted_shares"] + new_shares)
    summary = {
        "Offer price per share": offer_px, "Equity purchase price": equity_purchase,
        "Enterprise value paid": equity_purchase + T["net_debt"],
        "Implied EV / NI-based P/E paid": equity_purchase / T["net_income"][0],
        "Acquirer P/E": A["share_price"] / (A["net_income"][0] / A["diluted_shares"]),
        "New shares issued": new_shares, "Target holders' pro forma ownership": ownership_target,
        "Cash used": cash_used, "New debt raised": new_debt, "Financing fees": fin_fees,
        "Excess purchase price over book": excess, "Identified intangibles": intangibles,
        "Deferred tax liability": dtl, "Goodwill": goodwill,
    }
    return {"summary": summary, "eps": eps}


def sensitivity(d, premiums, stock_pcts, year=1):
    """Year-N accretion % across offer premium (rows) and % stock consideration (cols); rest funded with debt."""
    out = pd.DataFrame(index=[f"{p:.0%}" for p in premiums], columns=[f"{s:.0%} stock" for s in stock_pcts], dtype=float)
    for p in premiums:
        for s in stock_pcts:
            x = copy.deepcopy(d)
            x["offer_premium"] = p
            cash = x["consideration"]["cash_on_hand"]
            x["consideration"] = {"stock": s, "cash_on_hand": min(cash, 1 - s), "new_debt": 1 - s - min(cash, 1 - s)}
            out.loc[f"{p:.0%}", f"{s:.0%} stock"] = run(x)["eps"].loc["Accretion / (dilution) %", f"Year {year}"]
    out.index.name = "Offer premium"
    return out
