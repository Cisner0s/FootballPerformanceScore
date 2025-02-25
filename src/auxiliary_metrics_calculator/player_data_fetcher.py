import pandas as pd
from auxiliary_metrics_calculator.database_connection import logger, get_db_cursor
from auxiliary_metrics_calculator.utils.log_config import setup_logger

# Configure logger for player metrics
logger = setup_logger('player_data_fetcher', 'player_data_fetcher.log')


def fetch_offensive_dependency():
    """Retrieve raw data needed to compute offensive_dependency."""
    logger.info("Fetching raw data for offensive_dependency...")
    query = """
    WITH player_offensive_actions AS (
        SELECT s.player_id, s.match_id,
               SUM(ss.take_ons_successful) AS player_take_ons_successful,
               SUM(ss.progressive_carries) AS player_progressive_carries,
               SUM(ss.progressive_passes) AS player_progressive_passes,
               SUM(ss.shot_creating_actions) AS player_shot_creating_actions,
               SUM(ss.goal_creating_actions) AS player_goal_creating_actions,
               SUM(ss.goals) AS player_goals,
               SUM(ss.assists) AS player_assists
        FROM stats_summary ss
        JOIN stats s ON ss.stats_id = s.stats_id
        GROUP BY s.player_id, s.match_id
    ),
    team_offensive_actions AS (
        SELECT t.team_id, s.match_id,
               SUM(ss.take_ons_successful) AS team_take_ons_successful,
               SUM(ss.progressive_carries) AS team_progressive_carries,
               SUM(ss.progressive_passes) AS team_progressive_passes,
               SUM(ss.shot_creating_actions) AS team_shot_creating_actions,
               SUM(ss.goal_creating_actions) AS team_goal_creating_actions,
               SUM(ss.goals) AS team_goals,
               SUM(ss.assists) AS team_assists
        FROM stats_summary ss
        JOIN stats s ON ss.stats_id = s.stats_id
        JOIN players p ON s.player_id = p.player_id
        JOIN teams t ON p.team_id = t.team_id
        GROUP BY t.team_id, s.match_id
    )
    SELECT poa.player_id, poa.match_id, 
           poa.player_take_ons_successful, poa.player_progressive_carries, poa.player_progressive_passes,
           poa.player_shot_creating_actions, poa.player_goal_creating_actions, poa.player_goals, poa.player_assists,
           toa.team_take_ons_successful, toa.team_progressive_carries, toa.team_progressive_passes,
           toa.team_shot_creating_actions, toa.team_goal_creating_actions, toa.team_goals, toa.team_assists
    FROM player_offensive_actions poa
    JOIN team_offensive_actions toa 
    ON poa.match_id = toa.match_id 
    AND EXISTS (
        SELECT 1 
        FROM players p 
        WHERE p.player_id = poa.player_id 
        AND p.team_id = toa.team_id
    )
    """
    with get_db_cursor() as (cursor, _):
        try:
            cursor.execute(query)
            result = cursor.fetchall()
            if result:
                data = pd.DataFrame(result, columns=[
                    "player_id", "match_id", "player_take_ons_successful", "player_progressive_carries",
                    "player_progressive_passes", "player_shot_creating_actions", "player_goal_creating_actions",
                    "player_goals", "player_assists",
                    "team_take_ons_successful", "team_progressive_carries", "team_progressive_passes",
                    "team_shot_creating_actions", "team_goal_creating_actions", "team_goals", "team_assists"])
                logger.info(f"Fetched {len(data)} records for offensive_dependency.")
                return data
            else:
                logger.warning("No data fetched for offensive_dependency.")
                return pd.DataFrame(columns=[
                    "player_id", "match_id", "player_take_ons_successful", "player_progressive_carries",
                    "player_progressive_passes", "player_shot_creating_actions", "player_goal_creating_actions",
                    "player_goals", "player_assists",
                    "team_take_ons_successful", "team_progressive_carries", "team_progressive_passes",
                    "team_shot_creating_actions", "team_goal_creating_actions", "team_goals", "team_assists"])
        except Exception as e:
            logger.error(f"Error retrieving offensive_dependency data: {e}")
            raise

def fetch_defensive_dependency():
    """Retrieve raw data needed to compute defensive_dependency."""
    logger.info("Fetching raw data for defensive_dependency...")
    query = """
        WITH player_defensive_actions AS (
            SELECT s.player_id, s.match_id,
                   SUM(sd.tackles) AS player_tackles,
                   SUM(sd.blocks) AS player_blocks,
                   SUM(sd.interceptions) AS player_interceptions,
                   SUM(sd.clearances) AS player_clearances,
                   SUM(sd.challenge_won) AS player_challenge_won
            FROM stats_defensive_actions sd
            JOIN stats s ON sd.stats_id = s.stats_id
            GROUP BY s.player_id, s.match_id
        ),
        team_defensive_actions AS (
            SELECT t.team_id, s.match_id,
                   SUM(sd.tackles) AS team_tackles,
                   SUM(sd.blocks) AS team_blocks,
                   SUM(sd.interceptions) AS team_interceptions,
                   SUM(sd.clearances) AS team_clearances,
                   SUM(sd.challenge_won) AS team_challenge_won
            FROM stats_defensive_actions sd
            JOIN stats s ON sd.stats_id = s.stats_id
            JOIN players p ON s.player_id = p.player_id
            JOIN teams t ON p.team_id = t.team_id
            GROUP BY t.team_id, s.match_id
        )
        SELECT pda.player_id, pda.match_id, 
               pda.player_tackles, pda.player_blocks, pda.player_interceptions, pda.player_clearances, pda.player_challenge_won,
               tda.team_tackles, tda.team_blocks, tda.team_interceptions, tda.team_clearances, tda.team_challenge_won
        FROM player_defensive_actions pda
        JOIN team_defensive_actions tda 
        ON pda.match_id = tda.match_id 
        AND EXISTS (
            SELECT 1 
            FROM players p 
            WHERE p.player_id = pda.player_id 
            AND p.team_id = tda.team_id
        )
    """
    with get_db_cursor() as (cursor, _):
        try:
            cursor.execute(query)
            result = cursor.fetchall()
            if result:
                data = pd.DataFrame(result, columns=[
                    "player_id", "match_id", "player_tackles", "player_blocks", "player_interceptions",
                    "player_clearances", "player_challenge_won",
                    "team_tackles", "team_blocks", "team_interceptions", "team_clearances", "team_challenge_won"])
                logger.info(f"Fetched {len(data)} records for defensive_dependency.")
                return data
            else:
                logger.warning("No data fetched for defensive_dependency.")
                return pd.DataFrame(columns=[
                    "player_id", "match_id", "player_tackles", "player_blocks", "player_interceptions",
                    "player_clearances", "player_challenge_won",
                    "team_tackles", "team_blocks", "team_interceptions", "team_clearances", "team_challenge_won"])
        except Exception as e:
            logger.error(f"Error retrieving defensive_dependency data: {e}")
            raise

def fetch_combined_dependency():
    """Retrieve raw data needed to compute combined_dependency."""
    logger.info("Fetching raw data for combined_dependency...")
    query = """
        WITH offensive AS (
        SELECT player_id, match_id, metric_value AS normalized_offensive_dependency
        FROM player_metrics 
        WHERE metric_name = 'offensive_dependency'
    ),
    defensive AS (
        SELECT player_id, match_id, metric_value AS normalized_defensive_dependency
        FROM player_metrics 
        WHERE metric_name = 'defensive_dependency'
    )
    SELECT o.player_id, o.match_id, 
           o.normalized_offensive_dependency, 
           d.normalized_defensive_dependency
    FROM offensive o
    LEFT JOIN defensive d 
    ON o.player_id = d.player_id AND o.match_id = d.match_id
    UNION
    SELECT d.player_id, d.match_id, 
           o.normalized_offensive_dependency, 
           d.normalized_defensive_dependency
    FROM defensive d
    LEFT JOIN offensive o 
    ON d.player_id = o.player_id AND d.match_id = o.match_id
    """
    with get_db_cursor() as (cursor, _):
        try:
            cursor.execute(query)
            result = cursor.fetchall()
            if result:
                data = pd.DataFrame(result, columns=[
                    "player_id", "match_id", "normalized_offensive_dependency", "normalized_defensive_dependency"])
                logger.info(f"Fetched {len(data)} records for combined_dependency.")
                return data
            else:
                logger.warning("No data fetched for combined_dependency.")
                return pd.DataFrame(columns=[
                    "player_id", "match_id", "normalized_offensive_dependency", "normalized_defensive_dependency"])
        except Exception as e:
            logger.error(f"Error retrieving combined_dependency data: {e}")
            raise


def fetch_saving_performance():
    """Retrieve raw data needed to compute saving_performance."""
    logger.info("Fetching raw data for saving_performance...")
    query = """
       SELECT gk.player_id, gk.match_id, 
              gk.gk_goals_against AS goals_against, 
              gk.gk_psxg AS psxG,
              gk.gk_shots_on_target_against AS shots_on_target_against
       FROM goalkeeper_stats gk
       """
    with get_db_cursor() as (cursor, _):
        try:
            cursor.execute(query)
            result = cursor.fetchall()
            if result:
                data = pd.DataFrame(result, columns=[
                    "player_id", "match_id", "goals_against", "psxG", "shots_on_target_against"])
                logger.info(f"Fetched {len(data)} records for saving_performance.")
                return data
            else:
                logger.warning("No data fetched for saving_performance.")
                return pd.DataFrame(columns=[
                    "player_id", "match_id", "goals_against", "psxG", "shots_on_target_against"])
        except Exception as e:
            logger.error(f"Error retrieving saving_performance data: {e}")
            raise

def fetch_aerial_dominance():
    """Retrieve raw data needed to compute aerial_dominance."""
    logger.info("Fetching raw data for aerial_dominance...")
    query = """
    SELECT s.player_id, s.match_id, 
           sm.aerials_won AS aerial_duels_won,
           (sm.aerials_won + sm.aerials_lost) AS aerial_duels_contested
    FROM stats_miscellaneous sm
    JOIN stats s ON sm.stats_id = s.stats_id
    """
    with get_db_cursor() as (cursor, _):
        try:
            cursor.execute(query)
            result = cursor.fetchall()
            if result:
                data = pd.DataFrame(result, columns=[
                    "player_id", "match_id", "aerial_duels_won", "aerial_duels_contested"])
                logger.info(f"Fetched {len(data)} records for aerial_dominance.")
                return data
            else:
                logger.warning("No data fetched for aerial_dominance.")
                return pd.DataFrame(columns=[
                    "player_id", "match_id", "aerial_duels_won", "aerial_duels_contested"])
        except Exception as e:
            logger.error(f"Error retrieving aerial_dominance data: {e}")
            raise

def fetch_defensive_reading():
    """Retrieve raw data needed to compute defensive_reading."""
    logger.info("Fetching raw data for defensive_reading...")
    query = """
    SELECT s.player_id, s.match_id, 
           sda.interceptions AS interceptions,
           sda.clearances AS clearances,
           s.minutes_played AS minutes_played
    FROM stats_defensive_actions sda
    JOIN stats s ON sda.stats_id = s.stats_id
    """
    with get_db_cursor() as (cursor, _):
        try:
            cursor.execute(query)
            result = cursor.fetchall()
            if result:
                data = pd.DataFrame(result, columns=[
                    "player_id", "match_id", "interceptions", "clearances", "minutes_played"])
                logger.info(f"Fetched {len(data)} records for defensive_reading.")
                return data
            else:
                logger.warning("No data fetched for defensive_reading.")
                return pd.DataFrame(columns=[
                    "player_id", "match_id", "interceptions", "clearances", "minutes_played"])
        except Exception as e:
            logger.error(f"Error retrieving defensive_reading data: {e}")
            raise

def fetch_final_third_activity():
    """Retrieve raw data needed to compute final_third_activity."""
    logger.info("Fetching raw data for final_third_activity...")
    query = """
    SELECT s.player_id, s.match_id,
           sp.carries_into_final_third AS carries_into_final_third,
           sp.touches_att_3rd AS touches_att_3rd,
           sp.progressive_carries AS progressive_carries,
           sp.progressive_passes_received AS progressive_passes_received,
           sp.take_ons_attempted AS take_ons_attempted,
           sp.carries AS carries,
           sp.touches AS touches
    FROM stats_possession sp
    JOIN stats s ON sp.stats_id = s.stats_id
    """
    with get_db_cursor() as (cursor, _):
        try:
            cursor.execute(query)
            result = cursor.fetchall()
            if result:
                data = pd.DataFrame(result, columns=[
                    "player_id", "match_id", "carries_into_final_third", "touches_att_3rd",
                    "progressive_carries", "progressive_passes_received", "take_ons_attempted",
                    "carries", "touches"])
                logger.info(f"Fetched {len(data)} records for final_third_activity.")
                return data
            else:
                logger.warning("No data fetched for final_third_activity.")
                return pd.DataFrame(columns=[
                    "player_id", "match_id", "carries_into_final_third", "touches_att_3rd",
                    "progressive_carries", "progressive_passes_received", "take_ons_attempted",
                    "carries", "touches"])
        except Exception as e:
            logger.error(f"Error retrieving final_third_activity data: {e}")
            raise
