# M&A Accretion / Dilution Model

Merger model in Python: offer price and premium, stock / cash / new-debt consideration mix, target debt refinancing, purchase price allocation (intangibles, deferred tax liability, goodwill), three-year pro forma EPS, breakeven synergies, and premium × % stock sensitivity tables. Exports `output/merger_model.xlsx`.

```bash
pip install -r requirements.txt
python run.py        # base case in config/deal.json (illustrative inputs)
pytest -q            # 4 tests
```

**Base case:** 30% premium ($52/share, $10.4bn equity), 50% stock / 20% cash / 30% new debt. EPS is 9.3% dilutive in Year 1 (integration costs, intangible amortization, debt interest), roughly neutral in Year 2, and 5.1% accretive in Year 3 as synergies ramp to $350mm. Year-1 breakeven needs $379mm of pre-tax synergies.

**Tests:** breakeven synergies give exactly 0% accretion; the all-stock rule (accretive iff acquirer P/E > P/E paid) holds; cheap debt buying a low-P/E target is accretive; goodwill + intangibles − DTL = excess purchase price.

See `EXPLAINER.md` for the study guide.
