# M&A Accretion / Dilution Model

A merger model in Python: offer price and premium, a stock / cash / new-debt consideration mix, refinancing of the target's debt, purchase price allocation (intangibles, deferred tax liability, goodwill), three years of pro forma EPS, breakeven synergies, and premium × stock-mix sensitivity tables.

## Why it matters
Before a public company announces an acquisition, its board and bankers ask: *does this deal raise or lower our earnings per share, and how much synergy do we need for it to work?* The accretion/dilution model answers that. It is a core analysis in M&A advisory and a standard technical interview topic. The sensitivities show how the financing mix and the premium paid change the answer.

## Key results (illustrative AcquirerCo buys TargetCo, inputs in `config/deal.json`, $mm except per share)
**Deal:** 30% premium, $52.00 per share, $10,400 equity purchase price, $11,900 enterprise value. Consideration: 50% stock / 20% cash / 30% new debt. 65.0mm new shares are issued, so target holders own 11.5% of the combined company.

**Purchase price allocation:** excess over book $7,400, identified intangibles $2,220, deferred tax liability $555, **goodwill $5,735**.

| | Year 1 | Year 2 | Year 3 |
|---|---|---|---|
| Standalone EPS | $4.00 | $4.30 | $4.60 |
| Pro forma EPS | $3.63 | $4.26 | $4.83 |
| **Accretion / (dilution)** | **−9.3%** | **−0.8%** | **+5.1%** |
| Pre-tax synergies needed to break even | $379 | $277 | $174 |

The deal dilutes EPS in Year 1 because of integration costs, new intangible amortization and interest on the new debt. It becomes accretive by Year 3 as synergies ramp up. Paying with more stock lowers Year-1 dilution up to a point, but at 100% stock it dilutes more again. At a 50% premium and all-stock consideration, the deal is still dilutive in Year 3 (−2.1%).

![Accretion/dilution and Year-3 sensitivity](output/accretion_dilution.png)

## Methodology
1. **Offer:** the target's share price × (1 + premium) gives the equity purchase price. Adding the target's net debt gives the enterprise value paid.
2. **Funding:** the stock portion is converted into new acquirer shares at the acquirer's price. The cash portion uses balance-sheet cash, which loses its after-tax interest income. The debt portion is new borrowing, with after-tax interest and amortized financing fees. The target's existing debt is refinanced.
3. **Purchase price allocation:** excess purchase price over book value is allocated to identified intangibles (amortized over their life). A deferred tax liability is booked on the write-up. The remainder is goodwill, which is not amortized.
4. **Pro forma net income** = acquirer NI + target NI + after-tax synergies − after-tax integration costs − new interest − forgone interest on cash + interest saved on refinanced debt − new amortization − fee amortization.
5. **Pro forma EPS** = pro forma NI / (acquirer shares + new shares). Accretion = pro forma EPS / standalone EPS − 1.
6. **Breakeven synergies:** the pre-tax synergy that makes accretion exactly 0%.

## Project structure
```
run.py               prints the deal summary and EPS bridge; writes Excel and chart
merger/model.py      engine: funding, PPA, pro forma EPS, breakeven, sensitivities
config/deal.json     illustrative inputs
tests/test_merger.py 4 tests
output/              merger_model.xlsx and accretion_dilution.png
```

## How to run
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python run.py                        # base case in config/deal.json
python run.py --config my_deal.json  # any other deal
pytest -q                            # 4 tests
```
The tests check that breakeven synergies give exactly 0% accretion, that the all-stock rule holds (accretive if and only if the acquirer's P/E exceeds the P/E paid), that cheap debt used to buy a low-P/E target is accretive, and that goodwill + intangibles − DTL equals the excess purchase price.

## Tech stack
Python 3.11+, pandas, openpyxl, matplotlib.

## Limitations and next steps
- The companies and inputs are illustrative.
- EPS is the only lens. There is no contribution analysis, no pro forma credit metrics, and no value-creation (DCF of synergies vs premium) test.
- Next steps: pull real acquirer and target financials from SEC filings, add pro forma leverage and ratings thresholds, and add a contribution analysis.
