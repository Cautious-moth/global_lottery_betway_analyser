import pandas as pd
from analyzer import GAME_RULES, generate_lines, theoretical_jackpot_odds, load_draws

def test_lotto_generation():
    lines = generate_lines("South Africa Lotto 6/52 (current official format)", 10, seed=42)
    assert len(lines) == 10
    assert all(len(x["main_numbers"]) == 6 for x in lines)
    assert all(len(set(x["main_numbers"])) == 6 for x in lines)
    assert all(1 <= n <= 52 for x in lines for n in x["main_numbers"])

def test_powerball_generation():
    lines = generate_lines("South Africa Powerball 5/50 + 1/16", 10, seed=42)
    assert all(len(x["main_numbers"]) == 5 for x in lines)
    assert all(1 <= x["powerball"] <= 16 for x in lines)

def test_odds():
    assert theoretical_jackpot_odds("South Africa Lotto 6/52 (current official format)") == "1 in 20,358,520"
    assert theoretical_jackpot_odds("South Africa Powerball 5/50 + 1/16") == "1 in 33,900,160"

def test_loader_validates_rows():
    row = {"game":"South Africa Lotto 6/52 (current official format)",
           "draw_date":"2026-01-01", "n1":1, "n2":2, "n3":3, "n4":4,
           "n5":5, "n6":6, "bonus":7, "powerball":None}
    row.update({f"n{i}": None for i in range(7, 21)})
    df, issues = load_draws(pd.DataFrame([row]))
    assert len(df) == 1
