import streamlit as st
import pandas as pd
import plotly.express as px
from analyzer import GAME_RULES, load_draws, analyze_game, generate_lines, check_lines, theoretical_jackpot_odds

st.set_page_config(page_title="Global Lottery Analyser", page_icon="🌍", layout="wide")
st.title("🌍 Global Lottery & Betway Analyser")
st.caption("Historical draw statistics and random number generation. Not a prediction or betting-advice system.")

with st.sidebar:
    st.header("Historical data")
    uploaded = st.file_uploader("Upload draw-history CSV", type=["csv"])
    st.caption("Use the 20-number-column template included in data/draws_template.csv.")
    st.divider()
    region = st.selectbox("Region", ["All regions", "South Africa", "UK / Europe", "Australia / Canada", "Russia / Greece / Italy"])
    names = list(GAME_RULES)
    if region == "South Africa":
        names = [x for x in names if x.startswith("South Africa")]
    elif region == "UK / Europe":
        names = [x for x in names if x.startswith(("UK", "Health", "Euro", "Thunderball", "Lotto Hot", "Germany", "France"))]
    elif region == "Australia / Canada":
        names = [x for x in names if x.startswith(("Australia", "Canada"))]
    elif region == "Russia / Greece / Italy":
        names = [x for x in names if x.startswith(("Russia", "Greece", "Italy"))]
    game = st.selectbox("Game / draw format", names)
    window = st.selectbox("Frequency window", ["All draws", "Last 50", "Last 100", "Last 200"])
    limit = {"All draws":None,"Last 50":50,"Last 100":100,"Last 200":200}[window]

if uploaded:
    try:
        draws, issues = load_draws(pd.read_csv(uploaded))
    except Exception as e:
        st.error(str(e)); st.stop()
else:
    draws, issues = pd.DataFrame(), ["No historical dataset loaded. Upload verified draw history; no historical results are fabricated."]

for issue in issues:
    st.warning(issue)

selected = draws[draws.game == game].copy() if not draws.empty else draws
if limit and not selected.empty:
    selected = selected.sort_values("draw_date").tail(limit)
rule = GAME_RULES[game]

m1,m2,m3,m4 = st.columns(4)
m1.metric("Draws analysed", len(selected))
m2.metric("Main numbers", rule["main_count"])
m3.metric("Number pool", rule["main_max"])
m4.metric("Jackpot-style odds", theoretical_jackpot_odds(game))

if selected.empty:
    st.info("No historical data for this game. The number generator is available, but historical frequency statistics require verified results.")
else:
    result = analyze_game(selected, game)
    left,right = st.columns(2)
    with left:
        st.subheader("Number frequency")
        st.plotly_chart(px.bar(result["frequency"], x="number", y="count", labels={"number":"Number","count":"Appearances"}), use_container_width=True)
    with right:
        st.subheader("Odd/even distribution")
        st.plotly_chart(px.bar(result["odd_even"], x="split", y="draws"), use_container_width=True)
    x,y,z = st.columns(3)
    x.metric("Mean draw sum", f'{result["sum_mean"]:.1f}')
    y.metric("Most frequent", ", ".join(map(str,result["hot_numbers"][:8])) or "—")
    z.metric("Least frequent", ", ".join(map(str,result["cold_numbers"][:8])) or "—")
    st.subheader("Most frequent pairs")
    st.dataframe(pd.DataFrame(result["top_pairs"], columns=["Pair","Occurrences"]), use_container_width=True, hide_index=True)

st.divider()
st.header("🎲 Random line generator")
st.write("Uniform random selection only. It does not favour hot, cold or overdue numbers because past draws do not improve the odds of future independent draws.")
count = st.slider("Number of lines", 1, 20, 5)
seed = st.text_input("Optional seed (repeatable output)", "")
if st.button("Generate lines", type="primary"):
    st.session_state["lines"] = (game, generate_lines(game, count, int(seed) if seed.isdigit() else None))
if st.session_state.get("lines", (None,))[0] == game:
    rows = check_lines(st.session_state["lines"][1], game)
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    st.download_button("Download CSV", pd.DataFrame(rows).to_csv(index=False).encode(),
                       file_name="generated_lines.csv", mime="text/csv")

st.divider()
st.header("Betway market notes")
st.markdown("""
- Betway Lucky Numbers is a fixed-odds betting product on selected draw outcomes; it is not the same thing as buying an official lottery ticket.
- The Betway catalogue and live markets can change. Confirm the exact market, number format, odds, cutoff and settlement rules in your own account before placing a wager.
- This analyser does **not** connect to Betway, read account data, place bets or recommend stakes.
""")

st.divider()
st.header("💹 Betway fixed-odds market calculator")
st.write("Use the actual decimal odds and market terms displayed in your Betway account. This calculator does not fetch live odds or place bets.")

with st.expander("How the calculator works", expanded=True):
    st.markdown("""
    - **Break-even probability** = 1 ÷ decimal odds.
    - **Expected net value** = (your estimated win probability × net profit if successful) − (probability of losing × stake).
    - Your estimated probability must come from a valid probability model or the exact rules of the market. Past draw frequency alone is not a reliable forecast.
    - If you do not have a defensible probability estimate, use the break-even figure only; do not treat the calculator's output as a recommendation to bet.
    """)
col_a, col_b, col_c = st.columns(3)
with col_a:
    market_label = st.text_input("Market description", "Example: selected number appears")
with col_b:
    stake = st.number_input("Stake (ZAR)", min_value=1.0, value=10.0, step=1.0)
with col_c:
    decimal_odds = st.number_input("Decimal odds", min_value=1.01, value=2.00, step=0.05, format="%.2f")

estimated_percent = st.number_input(
    "Your independently estimated probability of winning (%)",
    min_value=0.0, max_value=100.0, value=0.0, step=0.5,
    help="Enter 0 if you do not have a defensible probability estimate. Do not derive it from hot/cold numbers."
)
break_even = 100.0 / decimal_odds
gross_return = stake * decimal_odds
net_profit = gross_return - stake
st.metric("Break-even probability", f"{break_even:.2f}%")
k1, k2, k3 = st.columns(3)
k1.metric("Potential gross return", f"R{gross_return:,.2f}")
k2.metric("Potential net profit", f"R{net_profit:,.2f}")
if estimated_percent > 0:
    p = estimated_percent / 100.0
    ev = p * net_profit - (1-p) * stake
    k3.metric("Modelled expected net value", f"R{ev:,.2f}")
    if estimated_percent < break_even:
        st.warning("Your entered probability is below the break-even probability. The modelled expected value is negative.")
    elif estimated_percent > break_even:
        st.info("Your entered probability exceeds break-even, but this is only as reliable as your probability estimate and the market terms.")
    else:
        st.info("Your entered probability is approximately at break-even.")
else:
    k3.metric("Modelled expected net value", "Not calculated")
    st.info("Enter a defensible probability estimate to calculate expected value. Odds alone do not establish whether a bet has value.")

st.caption("Check whether the displayed odds are decimal odds, whether the market is voided under any conditions, and how ties, cancellations and result corrections are settled.")
st.caption("Responsible play: use a fixed entertainment budget, never borrow or chase losses. Lottery outcomes are random.")
