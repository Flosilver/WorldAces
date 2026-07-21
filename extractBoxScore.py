import csv
import json
import os
from collections import defaultdict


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


def process_volleyball_games(folder_path, output_csv_path, target_team_name):
    """Processes JSON game files for the target team and exports a chronologically sorted CSV."""
    csv_headers = [
        "scheduledDate",
        "playerName",
        "jerseyNumber",
        "attack_attempts",
        "attack_kills",
        "attack_errors",
        "serve_attempts",
        "serve_aces",
        "serve_errors",
        "reception_attempts",
        "reception_perfect",
        "reception_positive",
        "reception_overpasses",
        "reception_errors",
        "block_solo",
        "block_assists",
        "block_errors",
        "block_touches",
        "setting_assists",
        "setting_errors",
        "setting_pass",
        "defense_digs",
        "defense_errors",
        "pointsPlayed",
        "pointsWonOnCourt",
    ]

    all_rows = []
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

        scheduled_date = game_data.get("scheduledDate", "")

        # Identify if target team is home or away in this game
        home_team = game_data.get("homeTeam", {})
        away_team = game_data.get("awayTeam", {})

        if home_team.get("name") == target_team_name:
            team_data = home_team
        elif away_team.get("name") == target_team_name:
            team_data = away_team
        else:
            # Target team did not participate in this match
            continue

        # Build map of player IDs to player metadata for the selected team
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

                # Track stats only if the player belongs to selected team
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

        # Append row for each player on team
        for p_id, info in my_team_players.items():
            stats = player_totals[p_id]

            row = [
                scheduled_date,
                info["name"],
                info["jersey"],
                stats["attack_attempts"],
                stats["attack_kills"],
                stats["attack_errors"],
                stats["serve_attempts"],
                stats["serve_aces"],
                stats["serve_errors"],
                stats["reception_attempts"],
                stats["reception_perfect"],
                stats["reception_positive"],
                stats["reception_overpasses"],
                stats["reception_errors"],
                stats["block_solo"],
                stats["block_assists"],
                stats["block_errors"],
                stats["block_touches"],
                stats["setting_assists"],
                stats["setting_errors"],
                stats["setting_pass"],
                stats["defense_digs"],
                stats["defense_errors"],
                stats["pointsPlayed"],
                stats["pointsWonOnCourt"],
            ]
            all_rows.append(row)

    # Sort output chronologically by date, then by player name
    all_rows.sort(key=lambda x: (x[0], x[1]))

    # Export to CSV
    with open(output_csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(csv_headers)
        writer.writerows(all_rows)

    print(
        f"Done! Aggregated {len(all_rows)} player entries to '{output_csv_path}'."
    )


# --- Main Execution Block ---
if __name__ == "__main__":
    folder_directory = "match_data"
    output_filename = "team_performance_chronological.csv"

    if not os.path.exists(folder_directory):
        print(f"Directory '{folder_directory}' does not exist.")
    else:
        available_teams = get_all_teams(folder_directory)

        if not available_teams:
            print(f"No team data found in '{folder_directory}'.")
        else:
            selected_team = prompt_user_for_team(available_teams)
            process_volleyball_games(
                folder_directory, output_filename, selected_team
            )