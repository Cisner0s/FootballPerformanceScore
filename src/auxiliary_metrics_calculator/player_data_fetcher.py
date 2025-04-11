import pandas as pd

from auxiliary_metrics_calculator.database_connection import logger, get_db_cursor
from auxiliary_metrics_calculator.utils.log_config import setup_logger

# Configure logger for player metrics
logger = setup_logger('player_data_fetcher', 'player_data_fetcher.log')


def execute_query(query, columns):
    """
    Execute a SQL query and return the results as a pandas DataFrame.

    Args:
        query (str): The SQL query to execute.
        columns (list): List of column names for the resulting DataFrame.

    Returns:
        pd.DataFrame: A DataFrame containing the query results. If no data is fetched, returns an empty DataFrame.

    Raises:
        ValueError: If query or columns are invalid.
        Exception: If there is an error executing the query.
    """
    if not query or not isinstance(query, str):
        raise ValueError("Query must be a non-empty string.")
    if not columns or not isinstance(columns, list):
        raise ValueError("Columns must be a non-empty list.")

    with get_db_cursor() as (cursor, _):
        try:
            cursor.execute(query)
            result = cursor.fetchall()
            if result:
                return pd.DataFrame(result, columns=columns)
            else:
                logger.warning("No data fetched.")
                return pd.DataFrame(columns=columns)
        except Exception as e:
            logger.error(f"Error executing query: {e}")
            raise


def fetch_offensive_dependency():
    """Retrieve raw data needed to compute offensive_dependency."""
    logger.info("Fetching raw data for offensive_dependency...")
    query = """
       WITH player_offensive_actions AS (
        SELECT s.player_id, s.match_id,
               COALESCE(SUM(sp.take_ons_successful), 0) AS player_take_ons_successful,
               COALESCE(SUM(sp.progressive_carries), 0) AS player_progressive_carries,
               COALESCE(SUM(sppr.progressive_passes), 0) AS player_progressive_passes,
               COALESCE(SUM(ss.shot_creating_actions), 0) AS player_shot_creating_actions,
               COALESCE(SUM(ss.goal_creating_actions), 0) AS player_goal_creating_actions,
               COALESCE(SUM(s.goals), 0) AS player_goals,
               COALESCE(SUM(s.assists), 0) AS player_assists
        FROM stats s
        LEFT JOIN stats_possession sp ON s.stats_id = sp.stats_id
        LEFT JOIN stats_passing sppr ON s.stats_id = sppr.stats_id
        LEFT JOIN stats_summary ss ON s.stats_id = ss.stats_id
        GROUP BY s.player_id, s.match_id
    ),
    team_offensive_actions AS (
        SELECT t.team_id, s.match_id,
               COALESCE(SUM(sp.take_ons_successful), 0) AS team_take_ons_successful,
               COALESCE(SUM(sp.progressive_carries), 0) AS team_progressive_carries,
               COALESCE(SUM(sppr.progressive_passes), 0) AS team_progressive_passes,
               COALESCE(SUM(ss.shot_creating_actions), 0) AS team_shot_creating_actions,
               COALESCE(SUM(ss.goal_creating_actions), 0) AS team_goal_creating_actions,
               COALESCE(SUM(s.goals), 0) AS team_goals,
               COALESCE(SUM(s.assists), 0) AS team_assists
        FROM stats s
        JOIN players p ON s.player_id = p.player_id
        JOIN teams t ON p.team_id = t.team_id
        LEFT JOIN stats_possession sp ON s.stats_id = sp.stats_id
        LEFT JOIN stats_passing sppr ON s.stats_id = sppr.stats_id
        LEFT JOIN stats_summary ss ON s.stats_id = ss.stats_id
        GROUP BY t.team_id, s.match_id
    )
    SELECT poa.player_id, poa.match_id, 
           poa.player_take_ons_successful, poa.player_progressive_carries, poa.player_progressive_passes,
           poa.player_shot_creating_actions, poa.player_goal_creating_actions, poa.player_goals, poa.player_assists,
           toa.team_take_ons_successful, toa.team_progressive_carries, toa.team_progressive_passes,
           toa.team_shot_creating_actions, toa.team_goal_creating_actions, toa.team_goals, toa.team_assists
    FROM player_offensive_actions poa
    JOIN players p ON poa.player_id = p.player_id
    JOIN teams t ON p.team_id = t.team_id
    JOIN team_offensive_actions toa ON toa.match_id = poa.match_id AND toa.team_id = t.team_id;

    """

    columns = [
        "player_id", "match_id", "player_take_ons_successful", "player_progressive_carries",
        "player_progressive_passes", "player_shot_creating_actions", "player_goal_creating_actions",
        "player_goals", "player_assists",
        "team_take_ons_successful", "team_progressive_carries", "team_progressive_passes",
        "team_shot_creating_actions", "team_goal_creating_actions", "team_goals", "team_assists"]

    return execute_query(query, columns)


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
    columns = [
        "player_id", "match_id", "player_tackles", "player_blocks", "player_interceptions",
        "player_clearances", "player_challenge_won",
        "team_tackles", "team_blocks", "team_interceptions", "team_clearances", "team_challenge_won"
    ]
    return execute_query(query, columns)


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
    columns = ["player_id", "match_id", "normalized_offensive_dependency", "normalized_defensive_dependency"]
    return execute_query(query, columns)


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
    columns = ["player_id", "match_id", "goals_against", "psxG", "shots_on_target_against"]
    return execute_query(query, columns)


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
    columns = ["player_id", "match_id", "aerial_duels_won", "aerial_duels_contested"]
    return execute_query(query, columns)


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
    columns = ["player_id", "match_id", "interceptions", "clearances", "minutes_played"]
    return execute_query(query, columns)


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
    columns = [
        "player_id", "match_id", "carries_into_final_third", "touches_att_3rd",
        "progressive_carries", "progressive_passes_received", "take_ons_attempted",
        "carries", "touches"
    ]
    return execute_query(query, columns)
