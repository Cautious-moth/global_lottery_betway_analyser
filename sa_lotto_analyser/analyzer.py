from __future__ import annotations
from collections import Counter
from itertools import combinations
from math import comb
import secrets
import pandas as pd

# Betway's South African Lucky Numbers page lists a broad international catalogue.
# These are draw formats, not guarantees that a market is currently open in a user's account.
# Verify the exact market, draw format and settlement rules on Betway before betting.
GAME_RULES = {
    # South Africa
    "South Africa Daily Lotto 5/36": {"main_count": 5, "main_max": 36, "power_max": None},
    "South Africa Powerball 5/50 + 1/16": {"main_count": 5, "main_max": 50, "power_max": 16},
    "South Africa Powerball Plus 5/50 + 1/20 (legacy)": {"main_count": 5, "main_max": 50, "power_max": 20},
    "South Africa Lotto 6/58 (legacy Betway market)": {"main_count": 6, "main_max": 58, "power_max": None},
    "South Africa Lotto Plus 6/58 (legacy Betway market)": {"main_count": 6, "main_max": 58, "power_max": None},
    "South Africa Lotto 6/52 (current official format)": {"main_count": 6, "main_max": 52, "power_max": None},
    "South Africa Lotto Plus 1 6/52": {"main_count": 6, "main_max": 52, "power_max": None},
    "South Africa Lotto 5 Max 6/52": {"main_count": 6, "main_max": 52, "power_max": None},
    # UK / Europe
    "UK 49s 6/49": {"main_count": 6, "main_max": 49, "power_max": None},
    "UK Free Lottery 6/75": {"main_count": 6, "main_max": 75, "power_max": None},
    "Health Lottery 5/50": {"main_count": 5, "main_max": 50, "power_max": None},
    "EuroMillions 5/50 + 2/12": {"main_count": 5, "main_max": 50, "power_max": 12},
    "EuroMillions Plus 5/50": {"main_count": 5, "main_max": 50, "power_max": None},
    "Thunderball 5/39": {"main_count": 5, "main_max": 39, "power_max": None},
    "Lotto Hotpicks 6/59": {"main_count": 6, "main_max": 59, "power_max": None},
    "EuroJackpot 5/50 + 2/12": {"main_count": 5, "main_max": 50, "power_max": 12},
    "Germany 6aus49 6/49": {"main_count": 6, "main_max": 49, "power_max": None},
    "France Lotto 5/49": {"main_count": 5, "main_max": 49, "power_max": None},
    "France Lotto 5/59": {"main_count": 5, "main_max": 59, "power_max": None},
    # Australia / Canada
    "Australia Powerball 7/35": {"main_count": 7, "main_max": 35, "power_max": None},
    "Australia Set for Life 7/44": {"main_count": 7, "main_max": 44, "power_max": None},
    "Australia Saturday Lotto 6/45": {"main_count": 6, "main_max": 45, "power_max": None},
    "Canada Lotto Max 7/50": {"main_count": 7, "main_max": 50, "power_max": None},
    "Canada Western Max 7/50": {"main_count": 7, "main_max": 50, "power_max": None},
    "Canada Atlantic 6/49": {"main_count": 6, "main_max": 49, "power_max": None},
    "Canada Lottario 6/45": {"main_count": 6, "main_max": 45, "power_max": None},
    "Canada Lotto 6/49": {"main_count": 6, "main_max": 49, "power_max": None},
    "Canada Bucko 5/41": {"main_count": 5, "main_max": 41, "power_max": None},
    "Canada SprintO 5/50": {"main_count": 5, "main_max": 50, "power_max": None},
    "Canada Triplex 5/41": {"main_count": 5, "main_max": 41, "power_max": None},
    # Russia / Greece / Italy
    "Russia Keno 20/80": {"main_count": 20, "main_max": 80, "power_max": None},
    "Russia Gosloto 5/36": {"main_count": 5, "main_max": 36, "power_max": None},
    "Russia Gosloto 5/50": {"main_count": 5, "main_max": 50, "power_max": None},
    "Russia Gosloto 4/20": {"main_count": 4, "main_max": 20, "power_max": None},
    "Russia Gosloto 7/49": {"main_count": 7, "main_max": 49, "power_max": None},
    "Russia Gosloto 6/45": {"main_count": 6, "main_max": 45, "power_max": None},
    "Greece Extra 5/35": {"main_count": 5, "main_max": 35, "power_max": None},
    "Greece Extra 5/45": {"main_count": 5, "main_max": 45, "power_max": None},
    "Greece Keno 20/80": {"main_count": 20, "main_max": 80, "power_max": None},
    "Italy 10e Lotto 20/90": {"main_count": 20, "main_max": 90, "power_max": None},
    "Italy Roma Lottery 5/90": {"main_count": 5, "main_max": 90, "power_max": None},
    "Italy VinciCasa 5/40": {"main_count": 5, "main_max": 40, "power_max": None},
}

BASE_COLUMNS = ["game", "draw_date", "n1", "n2", "n3", "n4", "n5", "n6", "n7", "n8", "n9", "n10",
                "n11", "n12", "n13", "n14", "n15", "n16", "n17", "n18", "n19", "n20", "bonus", "powerball"]

def load_draws(frame: pd.DataFrame):
    missing = [c for c in BASE_COLUMNS if c not in frame.columns]
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing))
    df = frame[BASE_COLUMNS].copy()
    df["game"] = df["game"].astype(str).str.strip()
    df["draw_date"] = pd.to_datetime(df["draw_date"], errors="coerce")
    for col in BASE_COLUMNS[2:]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=["game", "draw_date"])
    valid, invalid = [], 0
    for _, row in df.iterrows():
        game = row["game"]
        if game not in GAME_RULES:
            invalid += 1
            continue
        rule = GAME_RULES[game]
        nums = [int(row[f"n{i}"]) for i in range(1, 21) if pd.notna(row[f"n{i}"])]
        if len(nums) != rule["main_count"] or len(set(nums)) != len(nums):
            invalid += 1
            continue
        if min(nums) < 1 or max(nums) > rule["main_max"]:
            invalid += 1
            continue
        if rule["power_max"]:
            p = row["powerball"]
            if pd.isna(p) or int(p) < 1 or int(p) > rule["power_max"]:
                invalid += 1
                continue
        valid.append(row)
    out = pd.DataFrame(valid, columns=df.columns) if valid else df.iloc[0:0].copy()
    issues = []
    if invalid:
        issues.append(f"{invalid} row(s) excluded due to unsupported game, incorrect number count, duplicates or out-of-range values.")
    if out.empty and not issues:
        issues.append("No valid draw rows found.")
    return out.sort_values("draw_date"), issues

def analyze_game(draws: pd.DataFrame, game: str):
    rule = GAME_RULES[game]
    counter, pair_counter, odd_even = Counter(), Counter(), Counter()
    sums = []
    for _, row in draws.iterrows():
        nums = sorted(int(row[f"n{i}"]) for i in range(1, 21) if pd.notna(row[f"n{i}"]))
        counter.update(nums)
        pair_counter.update(combinations(nums, 2))
        sums.append(sum(nums))
        odd = sum(n % 2 for n in nums)
        odd_even[f"{odd} odd / {len(nums)-odd} even"] += 1
    freq = pd.DataFrame({"number": range(1, rule["main_max"] + 1)})
    freq["count"] = freq["number"].map(counter).fillna(0).astype(int)
    ordered = freq.sort_values(["count", "number"], ascending=[False, True])
    max_count, min_count = ordered["count"].max(), ordered["count"].min()
    hot = ordered.loc[ordered["count"] == max_count, "number"].astype(int).tolist() if max_count else []
    cold = ordered.loc[ordered["count"] == min_count, "number"].astype(int).tolist()
    return {"frequency": freq, "sum_mean": sum(sums)/len(sums) if sums else 0,
            "hot_numbers": hot, "cold_numbers": cold,
            "top_pairs": [(f"{a}-{b}", n) for (a,b),n in pair_counter.most_common(10)],
            "odd_even": pd.DataFrame([{"split":k,"draws":v} for k,v in odd_even.items()])}

def generate_lines(game: str, count: int = 5, seed: int | None = None):
    import random
    rule = GAME_RULES[game]
    rng = random.Random(seed) if seed is not None else secrets.SystemRandom()
    lines, seen = [], set()
    while len(lines) < count:
        main = tuple(sorted(rng.sample(range(1, rule["main_max"]+1), rule["main_count"])))
        power = rng.randint(1, rule["power_max"]) if rule["power_max"] else None
        key = (main, power)
        if key in seen:
            continue
        seen.add(key)
        lines.append({"game":game, "main_numbers":main, "powerball":power})
    return lines

def check_lines(lines, game):
    rows = []
    for i, line in enumerate(lines, 1):
        row = {"Line":i, "Game":game}
        for j,n in enumerate(line["main_numbers"],1):
            row[f"N{j}"] = n
        if line["powerball"] is not None:
            row["Powerball"] = line["powerball"]
        rows.append(row)
    return rows

def theoretical_jackpot_odds(game: str):
    r = GAME_RULES[game]
    total = comb(r["main_max"], r["main_count"])
    if r["power_max"]:
        total *= r["power_max"]
    return f"1 in {total:,}"
