import pandas as pd

from match_management.services.team_match_service import TeamMatchService
from match_management.utils.log_config import setup_logger
from match_management.utils.display_utils import display_logo


# Configurar pandas para mostrar todas las filas y columnas
pd.set_option('display.max_rows', None)  # Muestra todas las filas
pd.set_option('display.max_columns', None)  # Muestra todas las columnas
pd.set_option('display.width', 1000)  # Ajusta el ancho de la consola
pd.set_option('display.colheader_justify', 'center')  # Centra los encabezados

# Configure logger for main.py
logger = setup_logger(name="match_selection", log_file="match_selection.log", )

def main():
    logger.info("Program started.")
    try:
        service = TeamMatchService()

        # 1. List leagues
        leagues = service.get_leagues()
        logger.info(f"{len(leagues)} leagues available.")

        display_logo()

        print("Available leagues:")
        for i, league in enumerate(leagues):
            print(f"{i}: {league['name']} ({league['country']})")

        # Select a league
        while True:
            try:
                selected_league_index = int(input("\nSelect the league number: "))
                selected_league = leagues[selected_league_index]
                logger.info(f"Selected league: {selected_league['name']} ({selected_league['country']})")
                break
            except (ValueError, IndexError) as e:
                logger.warning(f"Invalid selection: {e}")
                print("Invalid selection. Please try again.")

        # 2. List teams in the selected league
        teams = service.get_teams(selected_league['id'])
        logger.info(f"{len(teams)} teams available in league '{selected_league['name']}'.")

        print("Available teams:")
        for i, team in enumerate(teams):
            print(f"{i}: {team}")

        # Select a team
        while True:
            try:
                selected_team_index = int(input("\nSelect the team number: "))
                selected_team = teams[selected_team_index]
                logger.info(f"Selected team: {selected_team}")
                break
            except (ValueError, IndexError) as e:
                logger.warning(f"Invalid selection: {e}")
                print("Invalid selection. Please try again.")

        # 3. List matches for the selected team
        matches = service.get_matches_by_team(selected_team)
        if not matches:
            logger.info(f"No matches available for team '{selected_team}'.")
            print(f"No matches available for team '{selected_team}'.")
            return

        logger.info(f"{len(matches)} matches found for team '{selected_team}'.")
        print("\nAvailable matches:")
        for i,match in enumerate(matches):
            print(f"{i}: {match['formatted']}")

        # Select a match
        while True:
            try:
                selected_match_index = int(input("\nSelect the match ID: "))
                selected_match = matches[selected_match_index]
                logger.info(f"Selected match: {selected_match['formatted']}")
                print(f"\nSelected match: {selected_match['formatted']}")
                break
            except (ValueError, StopIteration) as e:
                logger.warning(f"Invalid match selection: {e}")
                print("Invalid selection. Please try again.")

        # 4. Retrieve match details
        match_id = selected_match["match_id"]
        match_details = service.get_match_details(match_id)
        if not match_details:
            print("No match details found.")
            return

        # Create DataFrame for match details
        match_df = pd.DataFrame([match_details])
        print("\nMatch Details DataFrame:")
        print(match_df)

        # 5. Retrieve consolidated data for players and stats
        players_stats_df = service.consolidate_all_match_data(match_id)
        if players_stats_df.empty:
            print("No player data or statistics found.")
            return

        # Display the DataFrame
        print("\nPlayers and Statistics DataFrame:")
        print(players_stats_df)

        # Ask the user if they want to filter by a specific player or position
        while True:
            filter_choice = input("\nDo you want to view statistics for a specific player? (yes/no): ").strip().lower()
            if filter_choice in ['yes', 'no']:
                break
            print("Invalid choice. Please enter 'yes' or 'no'.")

        if filter_choice == 'yes':
            # Offer search options: by name or by position
            while True:
                search_option = input("\nSearch by (1) Name or (2) Position: ").strip()
                if search_option in ['1', '2']:
                    break
                print("Invalid choice. Please enter '1' or '2'.")

            if search_option == '1':
                # Search by player name
                search_name = input("Enter the player's name (first or last): ").strip().lower()
                filtered_df = players_stats_df[
                    players_stats_df['first_name'].str.lower(search_name) |
                    players_stats_df['last_name'].str.lower(search_name)
                    ]
            elif search_option == '2':
                # Search by position abbreviation
                print("Available position abbreviations in the match:")
                print(players_stats_df['played_positions_abbreviation'].unique())
                search_position = input("Enter the exact position abbreviation to filter by: ").strip()
                filtered_df = players_stats_df[
                    players_stats_df['played_positions_abbreviation'] == search_position
                ]

            # Display the filtered DataFrame
            if not filtered_df.empty:
                print("\nFiltered Player Statistics:")
                print(filtered_df)
            else:
                print("\nNo players found matching your criteria.")

        else:
            print("\nShowing all players and statistics.")


    except Exception as e:
        logger.error(f"Unexpected error in the program: {e}")
    finally:
        logger.info("Program ended.")

if __name__ == "__main__":
    main()