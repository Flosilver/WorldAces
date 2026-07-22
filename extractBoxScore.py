import csv
import json
import os
import re
from collections import defaultdict
from datetime import datetime, timezone


def get_all_teams(folder_path):
    """Scans the match data directory to compile a list of unique team names."""
    teams = set()
    for file_name in os.listdir(folder_path):
        if file_name.lower().endswith(".json"):
            file_path = os.path.join(folder_path, file_name)
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    game_data = json.load(f)
                    home_name = game_data.get("homeTeam", {}).get("name")
                    away_name = game_data.get("awayTeam", {}).get("name")
                    if home_name:
                        teams.add(home_name)
                    if away_name:
                        teams.add(away_name)
            except (json.JSONDecodeError, OSError):
                continue
    return sorted(list(teams))


def prompt_user_for_team(teams):
    """Prompts the user to select their team from a menu."""
    print("--- Select Your Team ---")
    for idx, team_name in enumerate(teams, start=1):
        print(f"[{idx}] {team_name}")
    print("------------------------")

    while True:
        choice = input(
            f"Enter the number corresponding to your team (1-{len(teams)}): "
        ).strip()
        if choice.isdigit():
            index = int(choice) - 1
            if 0 <= index < len(teams):
                selected_team = teams[index]
                print(f"\nSelected Team: '{selected_team}'\n")
                return selected_team
        print("Invalid selection. Please enter a valid number from the list.")


def calculate_ratio(numerator, denominator):
    """Helper to safely calculate ratio without division by zero."""
    if denominator <= 0:
        return 0.0
    return round(numerator / denominator, 3)





def format_date(raw_date_str):
    """Parses ISO date string and returns (datetime_obj, formatted_date_str).

    Removes timezone offsets to keep all datetime objects naive for safe
    comparisons.
    """
    if not raw_date_str:
        return datetime.min, ""

    try:
        clean_str = raw_date_str.replace("Z", "+00:00")
        dt = datetime.fromisoformat(clean_str)

        # Convert to naive (remove tzinfo) to avoid timezone mismatch errors
        if dt.tzinfo is not None:
            dt = dt.replace(tzinfo=None)

        formatted_str = dt.strftime("%Y-%m-%d %H:%M")
        return dt, formatted_str
    except ValueError:
        return datetime.min, raw_date_str


def sanitize_filename(name):
    """Replaces invalid OS characters with underscores for safe file saving."""
    return re.sub(r'[\\/*?:"<>|]', "_", name).replace(" ", "_")


def process_volleyball_games(folder_path, target_team_name):
    """Processes JSON game files for the target team and exports a chronologically sorted CSV

    named with team name and latest match date.
    """
    csv_headers = [
        "scheduledDate",
        "playerName",
        "jerseyNumber",
        # Attack
        "attack_attempts",
        "attack_kills",
        "attack_errors",
        "attack_efficiency",
        "attack_performance",
        # Serve
        "serve_attempts",
        "serve_aces",
        "serve_errors",
        "serve_efficiency",
        "serve_performance",
        # Reception
        "reception_attempts",
        "reception_perfect",
        "reception_positive",
        "reception_overpasses",
        "reception_errors",
        "reception_efficiency",
        "reception_performance",
        # Block
        "block_solo",
        "block_assists",
        "block_errors",
        "block_touches",
        "block_efficiency",
        "block_performance",
        # Setting & Defense
        "setting_assists",
        "setting_errors",
        "setting_pass",
        "defense_digs",
        "defense_errors",
        # Misc
        "pointsPlayed",
        "pointsWonOnCourt",
    ]

    extracted_entries = []
    latest_dt = datetime.min

    json_files = [
        f for f in os.listdir(folder_path) if f.lower().endswith(".json")
    ]

    print(
        f"Processing {len(json_files)} match files for '{target_team_name}'..."
    )

    for file_name in json_files:
        file_path = os.path.join(folder_path, file_name)

        with open(file_path, "r", encoding="utf-8") as f:
            try:
                game_data = json.load(f)
            except json.JSONDecodeError:
                print(f"Skipping invalid JSON file: {file_name}")
                continue

        raw_date = game_data.get("scheduledDate", "")
        dt_obj, formatted_date = format_date(raw_date)

        # Identify if target team is home or away
        home_team = game_data.get("homeTeam", {})
        away_team = game_data.get("awayTeam", {})

        if home_team.get("name") == target_team_name:
            team_data = home_team
        elif away_team.get("name") == target_team_name:
            team_data = away_team
        else:
            continue  # Target team didn't play in this match

        # Track the latest game date for this team
        if dt_obj > latest_dt:
            latest_dt = dt_obj

        # Build roster map
        roster = team_data.get("roster", [])
        my_team_players = {}
        for player in roster:
            p_id = player.get("id")
            first_name = player.get("name", {}).get("first", "")
            last_name = player.get("name", {}).get("last", "")
            full_name = f"{first_name} {last_name}".strip()
            jersey = player.get("jerseyNumber", "")

            my_team_players[p_id] = {"name": full_name, "jersey": jersey}

        # Aggregate stats across sets
        player_totals = defaultdict(lambda: defaultdict(int))
        sets = game_data.get("sets", [])

        for game_set in sets:
            box_scores = game_set.get("boxScores", [])
            for box in box_scores:
                p_id = box.get("playerId")

                if p_id in my_team_players:
                    for cat in [
                        "attack",
                        "serve",
                        "reception",
                        "block",
                        "setting",
                        "defense",
                    ]:
                        for stat, val in box.get(cat, {}).items():
                            player_totals[p_id][f"{cat}_{stat}"] += val

                    misc = box.get("misc", {})
                    player_totals[p_id]["pointsPlayed"] += misc.get(
                        "pointsPlayed", 0
                    )
                    player_totals[p_id]["pointsWonOnCourt"] += misc.get(
                        "pointsWonOnCourt", 0
                    )

        # Build CSV rows
        for p_id, info in my_team_players.items():
            stats = player_totals[p_id]

            # --- 1. ATTACK ---
            atk_attempts = stats["attack_attempts"]
            atk_eff = calculate_ratio(stats["attack_kills"], atk_attempts)
            atk_perf = calculate_ratio(
                atk_attempts - stats["attack_errors"], atk_attempts
            )

            # --- 2. SERVE ---
            srv_attempts = stats["serve_attempts"]
            srv_eff = calculate_ratio(stats["serve_aces"], srv_attempts)
            srv_perf = calculate_ratio(
                srv_attempts - stats["serve_errors"], srv_attempts
            )

            # --- 3. RECEPTION ---
            rec_attempts = stats["reception_attempts"]
            rec_eff = calculate_ratio(stats["reception_perfect"], rec_attempts)
            rec_perf = calculate_ratio(
                rec_attempts - stats["reception_errors"], rec_attempts
            )

            # --- 4. BLOCK ---
            blk_kills = stats["block_solo"] + stats["block_assists"]
            blk_attempts = stats["block_touches"]
            blk_eff = calculate_ratio(blk_kills, blk_attempts)
            blk_perf = calculate_ratio(
                blk_attempts - stats["block_errors"], blk_attempts
            )

            row = [
                formatted_date,
                info["name"],
                info["jersey"],
                # Attack
                stats["attack_attempts"],
                stats["attack_kills"],
                stats["attack_errors"],
                atk_eff,
                atk_perf,
                # Serve
                stats["serve_attempts"],
                stats["serve_aces"],
                stats["serve_errors"],
                srv_eff,
                srv_perf,
                # Reception
                stats["reception_attempts"],
                stats["reception_perfect"],
                stats["reception_positive"],
                stats["reception_overpasses"],
                stats["reception_errors"],
                rec_eff,
                rec_perf,
                # Block
                stats["block_solo"],
                stats["block_assists"],
                stats["block_errors"],
                stats["block_touches"],
                blk_eff,
                blk_perf,
                # Setting & Defense
                stats["setting_assists"],
                stats["setting_errors"],
                stats["setting_pass"],
                stats["defense_digs"],
                stats["defense_errors"],
                # Misc
                stats["pointsPlayed"],
                stats["pointsWonOnCourt"],
            ]

            extracted_entries.append((dt_obj, info["name"], row))

    if not extracted_entries:
        print("No match entries found for the selected team.")
        return

    # Sort output chronologically by datetime object, then by player name
    extracted_entries.sort(key=lambda x: (x[0], x[1]))

    # Construct dynamic output filename: [Sanitized_Team_Name]_[Latest_Date].csv
    clean_team = sanitize_filename(target_team_name)
    latest_date_str = (
        latest_dt.strftime("%Y-%m-%d_%H-%M")
        if latest_dt != datetime.min
        else "no_date"
    )
    output_filename = f"{clean_team}_{latest_date_str}.csv"

    # Export to CSV
    with open(output_filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(csv_headers)
        for _, _, row in extracted_entries:
            writer.writerow(row)

    print(f"Done! Aggregated {len(extracted_entries)} player entries.")
    print(f"Output saved as: '{output_filename}'")


# --- Main Execution Block ---
if __name__ == "__main__":
    folder_directory = "match_data"

    if not os.path.exists(folder_directory):
        print(f"Directory '{folder_directory}' does not exist.")
    else:
        available_teams = get_all_teams(folder_directory)

        if not available_teams:
            print(f"No team data found in '{folder_directory}'.")
        else:
            selected_team = prompt_user_for_team(available_teams)
            process_volleyball_games(folder_directory, selected_team)