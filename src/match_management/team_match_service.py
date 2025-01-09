from match_management.utils.log_config import setup_logger
from match_management.db_connection import connect_to_db

# Configure logger for team_match_service.py
logger = setup_logger(name="team_match_service", log_file="team_match_service.log")

class TeamMatchService:
    def __init__(self):
        try:
            self.connection = connect_to_db()
            logger.info("Database connection successfully established.")
        except Exception as e:
            logger.error(f"Error connecting to the database: {e}")
            raise

    def get_leagues(self):
        """Retrieve all leagues along with their country from the leagues table."""
        query = "SELECT league_id, name, country FROM leagues;"
        try:
            cursor = self.connection.cursor()
            cursor.execute(query)
            result = cursor.fetchall()
            leagues = [{"id": row[0], "name": row[1], "country": row[2]} for row in result]
            logger.info(f"Retrieved {len(leagues)} leagues from the database.")
            return leagues
        except Exception as e:
            logger.error(f"Error retrieving leagues: {e}")
            raise
        finally:
            cursor.close()

    def get_teams(self, league_id):
        """Retrieve teams belonging to a specific league."""
        query = """
        SELECT DISTINCT name 
        FROM teams 
        WHERE league_id = %s;
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute(query, (league_id,))
            result = cursor.fetchall()
            teams = [row[0] for row in result]  # Assuming the column is 'name'
            logger.info(f"Retrieved {len(teams)} teams for league ID '{league_id}'.")
            return teams
        except Exception as e:
            logger.error(f"Error retrieving teams for league ID '{league_id}': {e}")
            raise
        finally:
            cursor.close()

    def get_matches_by_team(self, team_name):
        """Retrieve matches for a specific team with formatted output."""
        query = """
        SELECT 
            m.match_id,
            ht.name AS home_team,  -- Get home team name from the teams table
            m.home_score,
            at.name AS away_team,  -- Get away team name from the teams table
            m.away_score,
            m.match_date,
            m.stadium
        FROM matches m
        JOIN teams ht ON m.home_team_id = ht.team_id
        JOIN teams at ON m.away_team_id = at.team_id
        WHERE ht.name = %s OR at.name = %s
        ORDER BY m.match_date;
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute(query, (team_name, team_name))
            result = cursor.fetchall()
            matches = [
                {
                    "match_id": row[0],
                    "formatted": f"{row[1]} {row[2]} - {row[3]} {row[4]} ({row[5].strftime('%d/%m/%Y')} - {row[6] or 'Unknown'})"
                }
                for row in result
            ]
            logger.info(f"Retrieved {len(matches)} matches for team '{team_name}'.")
            return matches
        except Exception as e:
            logger.error(f"Error retrieving matches for team '{team_name}': {e}")
            raise
        finally:
            cursor.close()
