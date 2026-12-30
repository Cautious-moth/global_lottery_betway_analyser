# Global Lottery & Betway Analyser

Python statistical engine + Streamlit dashboard for international lottery-style draw formats listed on Betway South Africa's Lucky Numbers information page.

## Run on Windows
```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```
If Python 3.12 is not installed, replace `-3.12` with another installed Python version that has compatible wheels for the requirements.
Open the local URL shown by Streamlit, usually http://localhost:8501.

## CSV
Use `data/draws_template.csv`. Required fields: `game`, `draw_date`, `n1` through `n20`, `bonus`, `powerball`. Game names must match `GAME_RULES` in `analyzer.py`. Leave unused number columns blank.

## Included game formats
The catalogue includes South African, UK/European, Australian, Canadian, Russian, Greek and Italian formats. It includes some legacy SA draw formats because Betway's public Lucky Numbers page lists them. Do not mix old and current rule eras. Verify each draw's actual rules before importing it.

## Data sources
- Betway South Africa Lucky Numbers catalogue: https://cdn2.betway.co.za/luckynumbers
- Betway terms and conditions: https://cdn.betway.co.za/terms-and-conditions
- South African National Lottery: https://www.nationallottery.co.za/
- International result archive/API references must be verified for accuracy, licensing and completeness before use.

This app intentionally does not invent historical results or scrape a betting account. Import a verified CSV dataset. Market availability, odds, cutoff times and settlement terms must be checked in Betway at the time of betting.

## Interpretation
Frequency, pairs, odd/even ratios and sums describe past samples. They do not predict independent future draws. The generator uses uniform random sampling. Jackpot odds shown are combinatorial odds for the configured draw format, not Betway market odds or the probability of winning every possible bet type.

## Responsible use
For statistical learning and entertainment only. Never treat this tool as an income strategy, chase losses, borrow to gamble or stake money needed for essentials.


## Two analysis modes

### Traditional lottery combinations
Select a draw format, import verified results and analyse number frequencies, pairs, odd/even distributions and draw sums. Generate uniformly random combinations and compare them with later results.

### Betway fixed-odds markets
The dashboard includes a manual fixed-odds calculator. Enter the decimal odds displayed in Betway, stake and an independently justified probability estimate. It calculates:
- break-even probability,
- potential gross return,
- potential net profit,
- modelled expected net value.

The calculator does not scrape Betway, retrieve account-specific markets, place bets or infer a reliable probability from historical number frequency. Never use hot/cold numbers as a predictive probability model. Confirm market terms and settlement rules in Betway.
