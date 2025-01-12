import pandas as pd
import pymysql

from match_management.utils.log_config import setup_logger
from match_management.services.db_connection import connect_to_db

# Configure logger for team_match_service.py
logger = setup_logger(name="team_match_service", log_file="team_match_service.log")

class TeamMatchService:
    def __init__(self, connection=None):
        try:
            # Permite inyectar una conexión existente o crea una nueva
            self.connection = connection or connect_to_db()
            if not self.connection.open:
                raise Exception("Connection to the database is not open.")
            logger.info("Database connection successfully established.")
        except Exception as e:
            logger.error(f"Error connecting to the database: {e}")
            raise

    def reconnect(self):
        """Reestablece la conexión a la base de datos."""
        try:
            logger.info("Reconnecting to the database...")
            self.connection = connect_to_db()
            logger.info("Database reconnection successful.")
        except Exception as e:
            logger.error(f"Failed to reconnect to the database: {e}")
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

    def get_match_details(self, match_id):
        """
        Retrieve detailed information about a specific match.

        Args:
            match_id (int): The ID of the match.

        Returns:
            dict: A dictionary containing the match details.
        """
        query = """
        SELECT 
            m.match_id, m.match_date, m.stadium,
            ht.name AS home_team, at.name AS away_team,
            ht.manager AS home_team_manager, at.manager AS away_team_manager,
            ht.image_path AS home_team_image_path, 
            at.image_path AS away_team_image_path,
            m.home_score, m.away_score
        FROM matches m
        JOIN teams ht ON m.home_team_id = ht.team_id
        JOIN teams at ON m.away_team_id = at.team_id
        WHERE m.match_id = %s;
        """
        try:
            cursor = self.connection.cursor(cursor=pymysql.cursors.DictCursor)
            cursor.execute(query, (match_id,))
            match_details = cursor.fetchone()

            if not match_details:
                logger.warning(f"No details found for match ID {match_id}.")
                return None

            logger.info(f"Details retrieved for match ID {match_id}.")
            return match_details
        except Exception as e:
            logger.error(f"Error retrieving match details for match ID {match_id}: {e}")
            raise
        finally:
            cursor.close()

    def get_players_and_positions(self, match_id):
        """
        Retrieve players with their habitual positions and played positions for a specific match.

        Args:
            match_id (int): The ID of the match.

        Returns:
            list: A list of dictionaries with player details and positions.
        """
        query = """
        SELECT 
            p.player_id, p.team_id, p.first_name, p.last_name, 
            p.nationality, p.birth_date, p.image_path,
            GROUP_CONCAT(DISTINCT pp.position_id) AS habitual_positions,
            GROUP_CONCAT(DISTINCT pos.abbreviation) AS habitual_positions_abbreviation,
            GROUP_CONCAT(DISTINCT ppm.position_id) AS played_positions,
            GROUP_CONCAT(DISTINCT pos2.abbreviation) AS played_positions_abbreviation
        FROM players p
        LEFT JOIN player_positions pp ON p.player_id = pp.player_id
        LEFT JOIN positions pos ON pp.position_id = pos.position_id
        JOIN player_positions_in_match ppm ON p.player_id = ppm.player_id
        LEFT JOIN positions pos2 ON ppm.position_id = pos2.position_id
        WHERE ppm.match_id = %s
        GROUP BY p.player_id;
        """
        try:
            cursor = self.connection.cursor(cursor=pymysql.cursors.DictCursor)
            cursor.execute(query, (match_id,))
            players = cursor.fetchall()

            logger.info(f"Players and positions retrieved for match ID {match_id}.")
            return players

        except Exception as e:
            logger.error(f"Error retrieving players and positions for match ID {match_id}: {e}")
            raise
        finally:
            cursor.close()

    def get_all_player_stats(self, match_id):
        """
        Retrieve and consolidate all statistics for players in a specific match.

        Args:
            match_id (int): The ID of the match.

        Returns:
            list: A list of dictionaries containing all player statistics.
        """
        query = """
        SELECT 
            s.player_id, s.match_id, s.jersey_number, s.minutes_played, s.goals, s.assists, s.yellow_cards, s.red_cards,
            ss.penalties_scored, ss.penalties_attempted, ss.shots, ss.shots_on_target, ss.touches, ss.tackles, 
            ss.interceptions, ss.blocks, ss.xG, ss.npxG, ss.xAG, ss.shot_creating_actions, ss.goal_creating_actions, 
            ss.passes_completed, ss.passes_attempted, ss.pass_completion_rate, ss.progressive_passes, ss.carries, 
            ss.progressive_carries, ss.take_ons_attempted, ss.take_ons_successful,
            sd.tackles AS defensive_tackles, sd.tackles_won, sd.tackles_def_3rd, sd.tackles_mid_3rd, sd.tackles_att_3rd, 
            sd.challenge_won, sd.challenges, sd.challenge_tackles_pct, sd.challenges_lost, sd.clearances, sd.errors,
            sm.cards_yellow, sm.cards_red, sm.cards_yellow_red, sm.fouls_committed, sm.fouls_drawn, sm.offsides, sm.crosses,
            sp.touches AS possession_touches, sp.touches_def_pen_area, sp.touches_def_3rd, sp.touches_mid_3rd, 
            sp.touches_att_3rd, sp.touches_att_pen_area, sp.touches_live_ball, sp.carries_distance, sp.carries_progressive_distance,
            sp.progressive_passes_received,
            gk.gk_shots_on_target_against, gk.gk_goals_against, gk.gk_saves, gk.gk_save_pct, gk.gk_passes_completed_launched, 
            gk.gk_passes_launched, gk.gk_passes_pct_launched, gk.gk_passes, gk.gk_passes_throws, gk.gk_pct_passes_launched, 
            gk.gk_passes_length_avg, gk.gk_goal_kicks, gk.gk_pct_goal_kicks_launched, gk.gk_goal_kick_length_avg, gk.gk_crosses, 
            gk.gk_crosses_stopped, gk.gk_crosses_stopped_pct, gk.gk_def_actions_outside_pen_area, gk.gk_avg_distance_def_actions
        FROM stats s
        LEFT JOIN stats_summary ss ON s.stats_id = ss.stats_id
        LEFT JOIN stats_defensive_actions sd ON s.stats_id = sd.stats_id
        LEFT JOIN stats_miscellaneous sm ON s.stats_id = sm.stats_id
        LEFT JOIN stats_possession sp ON s.stats_id = sp.stats_id
        LEFT JOIN goalkeeper_stats gk ON s.player_id = gk.player_id AND s.match_id = gk.match_id
        WHERE s.match_id = %s;
        """
        try:
            with self.connection.cursor(cursor=pymysql.cursors.DictCursor) as cursor:
                cursor.execute(query, (match_id,))
                all_stats = cursor.fetchall()
                logger.info(f"All statistics retrieved for match ID {match_id}.")
                return all_stats
        except Exception as e:
            logger.error(f"Error retrieving all statistics for match ID {match_id}: {e}")
            raise

    def consolidate_all_match_data(self, match_id):
        """
        Consolidate all data related to a match, including player statistics.

        Args:
            match_id (int): The ID of the match.

        Returns:
            pd.DataFrame: A DataFrame containing all data for the match.
        """
        # Retrieve match details
        #match_details = self.get_match_details(match_id)

        # Retrieve basic player information
        players = self.get_players_and_positions(match_id)

        # Retrieve full player statistics
        all_stats = self.get_all_player_stats(match_id)

        # Create a dictionary of statistics based on player_id
        stats_dict = {stat["player_id"]: stat for stat in all_stats}

        # Combine basic player information with their statistics
        for player in players:
            # Add statistics to the player, or fill with None if no statistics are available
            player.update(stats_dict.get(player["player_id"], {col: None for col in all_stats[0].keys()}))

        # Add match details to each player
        '''
        for player in players:
            player.update({
                "match_id": match_details["match_id"],
                "match_date": match_details["match_date"],
                "stadium": match_details["stadium"],
                "home_team": match_details["home_team"],
                "away_team": match_details["away_team"],
                "home_team_image_path": match_details["home_team_image_path"],
                "away_team_image_path": match_details["away_team_image_path"],
                "home_score": match_details["home_score"],
                "away_score": match_details["away_score"],
            })
        '''

        # Convert to DataFrame
        df = pd.DataFrame(players)

        # Rearrange columns: basic information first, statistics afterward
        basic_columns = [
            "player_id", "team_id", "first_name", "last_name", "nationality",
            "birth_date", "image_path", "habitual_positions_abbreviation",
            "played_positions_abbreviation"
        ]
        stat_columns = [col for col in df.columns if col not in basic_columns]
        df = df[basic_columns + stat_columns]

        return df



