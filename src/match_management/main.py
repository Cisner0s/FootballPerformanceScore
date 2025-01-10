import pandas as pd

from match_management.team_match_service import TeamMatchService
from match_management.utils.log_config import setup_logger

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

        # 5. Retrieve players and stats
        players_stats = service.get_all_player_stats(match_id)
        if not players_stats:
            print("No player statistics found.")
            return

        # Create DataFrame for players and stats
        players_stats_df = pd.DataFrame(players_stats)
        print("\nPlayers and Statistics DataFrame:")
        print(players_stats_df)

    except Exception as e:
        logger.error(f"Unexpected error in the program: {e}")
    finally:
        logger.info("Program ended.")

if __name__ == "__main__":
    main()