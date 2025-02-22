import pandas as pd

from auxiliary_metrics_calculator.database_connection import logger, get_db_cursor
from auxiliary_metrics_calculator.utils.log_config import setup_logger

logger = setup_logger('team_data_fetcher', 'team_data_fetcher.log')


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


def fetch_avg_goals_conceded():
    """Retrieve raw data needed to compute avg_goals_conceded."""
    logger.info("Fetching raw data for avg_goals_conceded...")
    query = """
    SELECT t.team_id, t.league_id,
           SUM(CASE WHEN m.home_team_id = t.team_id THEN m.away_score ELSE m.home_score END) AS goals_conceded,
           COUNT(*) AS matches_played
    FROM matches m
    JOIN teams t ON m.home_team_id = t.team_id OR m.away_team_id = t.team_id
    GROUP BY t.team_id, t.league_id
    """

    columns = ["team_id", "league_id", "goals_conceded", "matches_played"]
    return execute_query(query, columns)


def fetch_team_avg_assists():
    """Retrieve raw data needed to compute team_avg_assists."""
    logger.info("Fetching raw data for team_avg_assists...")
    query = """
    SELECT 
        t.team_id, 
        t.league_id,
        SUM(s.assists) AS total_assists,
        COUNT(DISTINCT m.match_id) AS matches_played
    FROM stats s
    JOIN players p ON s.player_id = p.player_id  -- Unimos con la tabla players
    JOIN teams t ON p.team_id = t.team_id        -- Filtramos por el equipo correcto
    JOIN matches m ON s.match_id = m.match_id
    GROUP BY t.team_id, t.league_id;
    """

    columns = ["team_id", "league_id", "total_assists", "matches_played"]
    return execute_query(query, columns)


def fetch_team_avg_possession():
    """Retrieve raw data needed to compute team_avg_possession, including teams with 0 data."""
    logger.info("Fetching raw data for team_avg_possession...")
    query = """
          WITH match_team_possession AS (
              SELECT p.team_id, m.match_id, 
                     (SUM(sp.touches) * 100.0) / (SELECT SUM(sp2.touches) 
                                                   FROM stats_possession sp2 
                                                   JOIN stats s2 ON sp2.stats_id = s2.stats_id 
                                                   JOIN players p2 ON s2.player_id = p2.player_id 
                                                   WHERE s2.match_id = m.match_id) AS possession_percentage
              FROM stats_possession sp
              JOIN stats s ON sp.stats_id = s.stats_id
              JOIN players p ON s.player_id = p.player_id
              JOIN matches m ON s.match_id = m.match_id
              GROUP BY p.team_id, m.match_id
          )
          SELECT t.team_id, t.league_id,
                 AVG(mt.possession_percentage) AS avg_possession
          FROM teams t
          LEFT JOIN match_team_possession mt ON mt.team_id = t.team_id
          GROUP BY t.team_id, t.league_id
          """

    columns = ["team_id", "league_id", "avg_possession"]
    return execute_query(query, columns)


def fetch_avg_shots_conceded():
    """Retrieve raw data needed to compute avg_shots_conceded."""
    logger.info("Fetching raw data for avg_shots_conceded...")
    query = """
            SELECT 
                t.team_id,
                t.league_id,
                CASE 
                    WHEN COUNT(DISTINCT m.match_id) > 0 THEN 
                        SUM(CASE 
                                WHEN m.home_team_id = t.team_id THEN COALESCE(away_team.total_shots, 0)
                                WHEN m.away_team_id = t.team_id THEN COALESCE(home_team.total_shots, 0)
                            END) / COUNT(DISTINCT m.match_id)
                    ELSE 0
                END AS avg_shots_conceded
            FROM 
                matches m
            JOIN 
                teams t ON m.home_team_id = t.team_id OR m.away_team_id = t.team_id
            LEFT JOIN (
                SELECT 
                    m.match_id,
                    t.team_id,
                    SUM(ss.shots) AS total_shots
                FROM 
                    matches m
                JOIN 
                    teams t ON m.home_team_id = t.team_id OR m.away_team_id = t.team_id
                JOIN 
                    stats s ON m.match_id = s.match_id
                JOIN 
                    players p ON s.player_id = p.player_id AND t.team_id = p.team_id
                JOIN 
                    stats_summary ss ON s.stats_id = ss.stats_id
                GROUP BY 
                    m.match_id, t.team_id
            ) home_team ON m.match_id = home_team.match_id AND m.home_team_id = home_team.team_id
            LEFT JOIN (
                SELECT 
                    m.match_id,
                    t.team_id,
                    SUM(ss.shots) AS total_shots
                FROM 
                    matches m
                JOIN 
                    teams t ON m.home_team_id = t.team_id OR m.away_team_id = t.team_id
                JOIN 
                    stats s ON m.match_id = s.match_id
                JOIN 
                    players p ON s.player_id = p.player_id AND t.team_id = p.team_id
                JOIN 
                    stats_summary ss ON s.stats_id = ss.stats_id
                GROUP BY 
                    m.match_id, t.team_id
            ) away_team ON m.match_id = away_team.match_id AND m.away_team_id = away_team.team_id
            GROUP BY 
                t.team_id, t.league_id;
        """

    columns = ["team_id", "league_id", "avg_shots_conceded"]
    return execute_query(query, columns)


def fetch_team_offensive_efficiency():
    """Retrieve raw data needed to compute team_offensive_efficiency."""
    logger.info("Fetching raw data for team_offensive_efficiency...")
    query = """
         WITH team_xG AS (
             SELECT p.team_id, s.match_id, SUM(ss.xG) AS total_xG
             FROM stats_summary ss
             JOIN stats s ON ss.stats_id = s.stats_id
             JOIN players p ON s.player_id = p.player_id
             GROUP BY p.team_id, s.match_id
         )
         SELECT t.team_id, t.league_id,
                SUM(CASE WHEN m.home_team_id = t.team_id THEN m.home_score ELSE 0 END +
                    CASE WHEN m.away_team_id = t.team_id THEN m.away_score ELSE 0 END) AS goals_scored,
                COALESCE(SUM(txG.total_xG), 0) AS total_xG,
                COUNT(DISTINCT m.match_id) AS matches_played
         FROM teams t
         JOIN matches m ON m.home_team_id = t.team_id OR m.away_team_id = t.team_id
         LEFT JOIN team_xG txG ON t.team_id = txG.team_id AND m.match_id = txG.match_id
         GROUP BY t.team_id, t.league_id
         """

    columns = ["team_id", "league_id", "goals_scored", "total_xG", "matches_played"]
    return execute_query(query, columns)


def fetch_team_avg_progressive_passes():
    """Retrieve raw data needed to compute team_avg_progressive_passes, including teams with 0 passes."""
    logger.info("Fetching raw data for team_avg_progressive_passes...")
    query = """
             WITH team_progressive_passes AS (
                 SELECT p.team_id, s.match_id, SUM(ss.progressive_passes) AS total_progressive_passes
                 FROM stats_summary ss
                 JOIN stats s ON ss.stats_id = s.stats_id
                 JOIN players p ON s.player_id = p.player_id
                 GROUP BY p.team_id, s.match_id
             )
             SELECT t.team_id, t.league_id,
                    COALESCE(SUM(tp.total_progressive_passes), 0) AS total_progressive_passes,
                    COUNT(DISTINCT m.match_id) AS matches_played
             FROM teams t
             LEFT JOIN matches m ON m.home_team_id = t.team_id OR m.away_team_id = t.team_id
             LEFT JOIN team_progressive_passes tp ON t.team_id = tp.team_id AND m.match_id = tp.match_id
             GROUP BY t.team_id, t.league_id
         """

    columns = ["team_id", "league_id", "total_progressive_passes", "matches_played"]
    return execute_query(query, columns)


def fetch_team_defensive_activity():
    """Retrieve raw data needed to compute team_defensive_activity."""
    logger.info("Fetching raw data for team_defensive_activity...")
    query = """
         WITH team_defensive_actions AS (
             SELECT p.team_id, s.match_id, 
                    SUM(sd.tackles + sd.blocks + sd.interceptions + sd.clearances + sd.challenges) AS total_defensive_actions
             FROM stats_defensive_actions sd
             JOIN stats s ON sd.stats_id = s.stats_id
             JOIN players p ON s.player_id = p.player_id
             GROUP BY p.team_id, s.match_id
         )
         SELECT t.team_id, t.league_id,
                COALESCE(SUM(tda.total_defensive_actions), 0) AS total_defensive_actions,
                COUNT(DISTINCT m.match_id) AS matches_played
         FROM teams t
         LEFT JOIN matches m ON m.home_team_id = t.team_id OR m.away_team_id = t.team_id
         LEFT JOIN team_defensive_actions tda ON t.team_id = tda.team_id AND m.match_id = tda.match_id
         GROUP BY t.team_id, t.league_id
         """

    columns = ["team_id", "league_id", "total_defensive_actions", "matches_played"]
    return execute_query(query, columns)


def fetch_team_effective_shot_ratio():
    """Retrieve raw data needed to compute team_effective_shot_ratio."""
    logger.info("Fetching raw data for team_effective_shot_ratio...")
    query = """
        WITH team_shots AS (
            SELECT p.team_id, s.match_id, SUM(ss.shots_on_target) AS total_shots_on_target
            FROM stats_summary ss
            JOIN stats s ON ss.stats_id = s.stats_id
            JOIN players p ON s.player_id = p.player_id
            GROUP BY p.team_id, s.match_id
        )
        SELECT t.team_id, t.league_id,
               SUM(CASE WHEN m.home_team_id = t.team_id THEN m.home_score ELSE 0 END +
                   CASE WHEN m.away_team_id = t.team_id THEN m.away_score ELSE 0 END) AS goals_scored,
               COALESCE(SUM(ts.total_shots_on_target), 0) AS total_shots_on_target,
               COUNT(DISTINCT m.match_id) AS matches_played
        FROM teams t
        LEFT JOIN matches m ON m.home_team_id = t.team_id OR m.away_team_id = t.team_id
        LEFT JOIN team_shots ts ON t.team_id = ts.team_id AND m.match_id = ts.match_id
        GROUP BY t.team_id, t.league_id
        """

    columns = ["team_id", "league_id", "goals_scored", "total_shots_on_target", "matches_played"]
    return execute_query(query, columns)


def fetch_possession_efficiency():
    """Retrieve raw data needed to compute possession_efficiency."""
    logger.info("Fetching raw data for possession_efficiency...")
    query = """
                SELECT t.team_id, t.league_id,
                       SUM(CASE WHEN m.home_team_id = t.team_id THEN m.home_score ELSE 0 END +
                           CASE WHEN m.away_team_id = t.team_id THEN m.away_score ELSE 0 END) AS goals_scored,
                       tm.metric_value AS team_avg_possession
                FROM teams t
                LEFT JOIN matches m ON m.home_team_id = t.team_id OR m.away_team_id = t.team_id
                LEFT JOIN team_metrics tm ON t.team_id = tm.team_id AND tm.metric_name = 'team_avg_possession'
                GROUP BY t.team_id, t.league_id, tm.metric_value
                """

    columns = ["team_id", "league_id", "goals_scored", "team_avg_possession"]
    return execute_query(query, columns)


def fetch_team_avg_successful_dribbles():
    """Retrieve raw data needed to compute team_avg_successful_dribbles."""
    logger.info("Fetching raw data for team_avg_successful_dribbles...")
    query = """
          WITH team_dribbles AS (
              SELECT p.team_id, s.match_id, SUM(sp.take_ons_successful) AS total_successful_dribbles
              FROM stats_possession sp
              JOIN stats s ON sp.stats_id = s.stats_id
              JOIN players p ON s.player_id = p.player_id
              GROUP BY p.team_id, s.match_id
          )
          SELECT t.team_id, t.league_id,
                 COALESCE(SUM(td.total_successful_dribbles), 0) AS total_successful_dribbles,
                 COUNT(DISTINCT m.match_id) AS matches_played
          FROM teams t
          LEFT JOIN matches m ON m.home_team_id = t.team_id OR m.away_team_id = t.team_id
          LEFT JOIN team_dribbles td ON t.team_id = td.team_id AND m.match_id = td.match_id
          GROUP BY t.team_id, t.league_id
          """

    columns = ["team_id", "league_id", "total_successful_dribbles", "matches_played"]
    return execute_query(query, columns)


def fetch_team_difficulty_index():
    """Retrieve raw data needed to compute team_difficulty_index."""
    logger.info("Fetching raw data for team_difficulty_index...")
    query = """
        SELECT t.team_id, t.league_id, 
               tm_off.metric_value AS team_offensive_efficiency,
               tm_def.metric_value AS avg_goals_conceded
        FROM teams t
        LEFT JOIN team_metrics tm_off ON t.team_id = tm_off.team_id AND tm_off.metric_name = 'team_offensive_efficiency'
        LEFT JOIN team_metrics tm_def ON t.team_id = tm_def.team_id AND tm_def.metric_name = 'avg_goals_conceded'
        """

    columns = ["team_id", "league_id", "team_offensive_efficiency", "avg_goals_conceded"]
    return execute_query(query, columns)
