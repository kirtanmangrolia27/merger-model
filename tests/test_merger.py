import copy
from merger.model import load, run

D = load("config/deal.json")


def test_all_cash_no_synergy_cheap_debt_is_accretive_when_target_pe_low():
    # target P/E (after premium) of 10x vs after-tax cost of debt 7%*(1-25%)=5.25% -> earnings yield 10% > 5.25% -> accretive
    d = copy.deepcopy(D)
    d["consideration"] = {"stock": 0, "cash_on_hand": 0, "new_debt": 1}
    d["synergies_pretax"] = [0, 0, 0]; d["integration_costs_pretax"] = [0, 0, 0]
    d["transaction_fees"] = 0; d["financing_fees_pct_new_debt"] = 0; d["intangibles_pct_of_excess"] = 0
    d["refinance_target_debt"] = False
    d["target"]["share_price"] = 25.0; d["offer_premium"] = 0.0     # P/E = 25*200/500 = 10x
    assert run(d)["eps"].loc["Accretion / (dilution) %", "Year 1"] > 0


def test_all_stock_rule_of_thumb():
    # all-stock, no synergies/fees: accretive iff acquirer P/E > P/E paid
    d = copy.deepcopy(D)
    d["consideration"] = {"stock": 1, "cash_on_hand": 0, "new_debt": 0}
    for k in ["synergies_pretax", "integration_costs_pretax"]:
        d[k] = [0, 0, 0]
    d["transaction_fees"] = 0; d["intangibles_pct_of_excess"] = 0; d["refinance_target_debt"] = False
    s = run(d)["summary"]
    acc = run(d)["eps"].loc["Accretion / (dilution) %", "Year 1"]
    assert (acc > 0) == (s["Acquirer P/E"] > s["Implied EV / NI-based P/E paid"])


def test_breakeven_synergies_make_eps_neutral():
    d = copy.deepcopy(D)
    be = run(d)["eps"].loc["Pre-tax synergies to break even", "Year 1"]
    d["synergies_pretax"][0] = be
    assert abs(run(d)["eps"].loc["Accretion / (dilution) %", "Year 1"]) < 1e-9


def test_goodwill_plus_intangibles_less_dtl_equals_excess():
    s = run(D)["summary"]
    assert abs(s["Goodwill"] + s["Identified intangibles"] - s["Deferred tax liability"] - s["Excess purchase price over book"]) < 1e-9
