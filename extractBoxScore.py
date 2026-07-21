import csv
import json
import os
from collections import defaultdict


def process_volleyball_games(folder_path, output_csv_path):
    """Scans a directory for JSON game files, aggregates box scores for homeTeam players,

    and exports a chronologically sorted CSV.
    """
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

    # Get all .json files in the specified directory
    if not os.path.exists(folder_path):
        print(f"Directory '{folder_path}' does not exist.")
        return

    json_files = [
        f for f in os.listdir(folder_path) if f.lower().endswith(".json")
    ]

    if not json_files:
        print(f"No JSON files found in '{folder_path}'.")
        return

    print(f"Found {len(json_files)} JSON file(s) in '{folder_path}'. Processing...")

    for file_name in json_files:
        file_path = os.path.join(folder_path, file_name)

        with open(file_path, "r", encoding="utf-8") as f:
            try:
                game_data = json.load(f)
            except json.JSONDecodeError:
                print(f"Skipping invalid JSON file: {file_name}")
                continue

        scheduled_date = game_data.get("scheduledDate", "")

        # Extract home team player mapping {playerId: {"name": ..., "jersey": ...}}
        home_team = game_data.get("homeTeam", {})
        roster = home_team.get("roster", [])

        my_team_players = {}
        for player in roster:
            p_id = player.get("id")
            first_name = player.get("name", {}).get("first", "")
            last_name = player.get("name", {}).get("last", "")
            full_name = f"{first_name} {last_name}".strip()
            jersey = player.get("jerseyNumber", "")

            my_team_players[p_id] = {"name": full_name, "jersey": jersey}

        # Aggregate stats across all sets for players in your team
        player_totals = defaultdict(lambda: defaultdict(int))

        sets = game_data.get("sets", [])
        for game_set in sets:
            box_scores = game_set.get("boxScores", [])
            for box in box_scores:
                p_id = box.get("playerId")

                # Filter only for players on your team roster
                if p_id in my_team_players:
                    # Sum up category stats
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

                    # Sum up misc stats
                    misc = box.get("misc", {})
                    player_totals[p_id]["pointsPlayed"] += misc.get(
                        "pointsPlayed", 0
                    )
                    player_totals[p_id]["pointsWonOnCourt"] += misc.get(
                        "pointsWonOnCourt", 0
                    )

        # Build CSV rows for this game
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

    # Sort ALL extracted rows chronologically by scheduledDate, then by player name
    all_rows.sort(key=lambda x: (x[0], x[1]))

    # Write output to CSV
    with open(output_csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(csv_headers)
        writer.writerows(all_rows)

    print(
        f"Successfully aggregated {len(all_rows)} player performance rows across all matches."
    )
    print(f"Output saved to: {output_csv_path}")


# --- Main Execution Block ---
if __name__ == "__main__":
    folder_directory = "match_data"
    output_filename = "team_performance_chronological.csv"

    process_volleyball_games(folder_directory, output_filename)