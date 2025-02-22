import pandas as pd
from auxiliary_metrics_calculator.database_connection import logger, get_db_cursor

from decimal import Decimal

from auxiliary_metrics_calculator.utils.log_config import setup_logger

# Configure logger for match metrics
logger = setup_logger('match_metrics', 'match_metrics.log')



def set_match_metrics():
    """Fetch required data from the database and pass it to specific calculation functions."""
    logger.info("Fetching data for match_pressure...")
    data = fetch_match_pressure()
    if data is not None and not data.empty:
        logger.info("Calculating match pressure...")
        calculated_data = calculate_match_pressure(data)
        store_metrics(calculated_data, "match_pressure")
    logger.info("Finished processing match_pressure.")

    logger.info("Fetching data for match_intensity...")
    data = fetch_match_intensity()
    if data is not None and not data.empty:
        logger.info("Calculating match intensity...")
        calculated_data = calculate_match_intensity(data)
        store_metrics(calculated_data, "match_intensity")
    logger.info("Finished processing match_intensity.")


def fetch_match_pressure():
    """Retrieve raw data needed to compute match_pressure."""
    logger.info("Fetching raw data for match_pressure...")
    query = """
      SELECT m.match_id,
             CASE WHEN ABS(m.home_score - m.away_score) = 1 THEN 1.5 ELSE 1 END AS fscoreline,
             CASE 
                 WHEN (home_team.name, away_team.name) IN (
                     ('Barcelona', 'Real Madrid'), ('Real Madrid', 'Barcelona'),
                     ('Atlético Madrid', 'Real Madrid'), ('Real Madrid', 'Atlético Madrid'),
                     ('Barcelona', 'Espanyol'), ('Espanyol', 'Barcelona'),
                     ('Sevilla', 'Betis'), ('Betis', 'Sevilla'),
                     ('Athletic Club', 'Real Sociedad'), ('Real Sociedad', 'Athletic Club'),
                     ('Liverpool', 'Manchester Utd'), ('Manchester Utd', 'Liverpool'),
                     ('Manchester City', 'Manchester Utd'), ('Manchester Utd', 'Manchester City'),
                     ('Liverpool', 'Everton'), ('Everton', 'Liverpool'),
                     ('Arsenal', 'Tottenham'), ('Tottenham', 'Arsenal'),
                     ('Chelsea', 'Fulham'), ('Fulham', 'Chelsea'),
                     ('Chelsea', 'Liverpool'), ('Liverpool', 'Chelsea'),
                     ('Bayern Munich', 'Dortmund'), ('Dortmund', 'Bayern Munich'),
                     ('Eint Frankfurt', 'Mainz 05'), ('Mainz 05', 'Eint Frankfurt'),
                     ('Juventus', 'Inter'), ('Inter', 'Juventus'),
                     ('Milan', 'Inter'), ('Inter', 'Milan'),
                     ('Torino', 'Juventus'), ('Juventus', 'Torino'),
                     ('Fiorentina', 'Juventus'), ('Juventus', 'Fiorentina'),
                     ('Paris S-G', 'Marseille'), ('Marseille', 'Paris S-G'),
                     ('Lyon', 'Saint-Étienne'), ('Saint-Étienne', 'Lyon'),
                     ('Lille', 'Lens'), ('Lens', 'Lille')
                 ) THEN 2 ELSE 1
             END AS fimportance
      FROM matches m
      JOIN teams home_team ON m.home_team_id = home_team.team_id
      JOIN teams away_team ON m.away_team_id = away_team.team_id
      """
    with get_db_cursor() as (cursor, _):
        try:
            cursor.execute(query)
            result = cursor.fetchall()
            if result:
                data = pd.DataFrame(result, columns=["match_id", "fscoreline", "fimportance"])
                logger.info(f"Fetched {len(data)} records for match_pressure.")
                return data
            else:
                logger.warning("No data fetched for match_pressure.")
                return pd.DataFrame(columns=["match_id", "fscoreline", "fimportance"])
        except Exception as e:
            logger.error(f"Error retrieving match_pressure data: {e}")
            raise

def calculate_match_pressure(data):
    """Compute match_pressure metric and normalize values using min-max scaling with epsilon."""
    logger.info("Calculating match_pressure...")

    data["match_pressure"] = data["fscoreline"].astype(float) * data["fimportance"].astype(float)

    logger.info("Logging match pressure calculations...")
    data.apply(
        lambda row: logger.info(
            f"Match ID -> {row['match_id']}: {row['fscoreline']} * {row['fimportance']} = {row['match_pressure']}"
        ),
        axis=1
    )

    min_val = float(data["match_pressure"].min())
    max_val = float(data["match_pressure"].max())

    # Encontrar los índices de los equipos con el máximo y mínimo
    max_team_idx = data["match_pressure"].idxmax()
    min_team_idx = data["match_pressure"].idxmin()

    # Obtener los team_id correspondientes
    max_team_id = data.loc[max_team_idx, "match_id"]
    min_team_id = data.loc[min_team_idx, "match_id"]

    # Log para mostrar el máximo, mínimo y sus team_id
    logger.info(f"Maximum match_pressure: {max_val}, Match ID: {max_team_id}")
    logger.info(f"Minimum match_pressure: {min_val}, Match ID: {min_team_id}")

    if min_val < 0:
        data["match_pressure"] += abs(min_val)
        max_val += abs(min_val)
        min_val = 0.0

    def normalize(value, min_val, max_val):
        if max_val > min_val:
            epsilon = 0.1  # Evitar valores extremos de 0 y 1
            normalized_value = (float(value) - min_val) / (max_val - min_val)
            return epsilon + (1 - 2 * epsilon) * normalized_value
        else:
            return 0.5

    data["normalized_match_pressure"] = data["match_pressure"].apply(
        lambda x: normalize(x, min_val, max_val)
    )

    logger.info("Finished calculating match_pressure.")
    return data[["match_id", "match_pressure", "normalized_match_pressure"]]

def fetch_match_intensity():
    """Retrieve raw data needed to compute match_intensity."""
    logger.info("Fetching raw data for match_intensity...")
    query = """
     WITH match_actions AS (
         SELECT s.match_id, 
                SUM(sd.tackles + sd.blocks + sd.interceptions + sd.clearances +sd.challenges) AS total_match_actions
         FROM stats_defensive_actions sd
         JOIN stats s ON sd.stats_id = s.stats_id
         JOIN matches m ON s.match_id = m.match_id
         GROUP BY s.match_id
     )
     SELECT ma.match_id, 
            SUM(ma.total_match_actions) AS total_match_actions,
            lm.metric_value AS league_def_actions
     FROM match_actions ma
     JOIN matches m ON ma.match_id = m.match_id
     JOIN teams t ON m.home_team_id = t.team_id OR m.away_team_id = t.team_id
     JOIN leagues l ON t.league_id = l.league_id
     JOIN league_metrics lm ON l.league_id = lm.league_id AND lm.metric_name = 'league_def_actions'
     GROUP BY ma.match_id, lm.metric_value
     """
    with get_db_cursor() as (cursor, _):
        try:
            cursor.execute(query)
            result = cursor.fetchall()
            if result:
                data = pd.DataFrame(result, columns=["match_id", "total_match_actions", "league_def_actions"])
                logger.info(f"Fetched {len(data)} records for match_intensity.")
                return data
            else:
                logger.warning("No data fetched for match_intensity.")
                return pd.DataFrame(columns=["match_id", "total_match_actions", "league_def_actions"])
        except Exception as e:
            logger.error(f"Error retrieving match_intensity data: {e}")
            raise


def calculate_match_intensity(data):
    """Compute match_intensity metric and normalize values using min-max scaling with epsilon."""
    logger.info("Calculating match_intensity...")

    data["match_intensity"] = data["total_match_actions"].astype(float) / data["league_def_actions"].astype(float)

    logger.info("Logging match intensity calculations...")
    data.apply(
        lambda row: logger.info(
            f"Match ID -> {row['match_id']}: {row['total_match_actions']} / {row['league_def_actions']} = {row['match_intensity']}"
        ),
        axis=1
    )

    min_val = float(data["match_intensity"].min())
    max_val = float(data["match_intensity"].max())

    if min_val < 0:
        data["match_intensity"] += abs(min_val)
        max_val += abs(min_val)
        min_val = 0.0

    def normalize(value, min_val, max_val):
        if max_val > min_val:
            epsilon = 0.1  # Evitar valores extremos de 0 y 1
            normalized_value = (float(value) - min_val) / (max_val - min_val)
            return epsilon + (1 - 2 * epsilon) * normalized_value
        else:
            return 0.5

    data["normalized_match_intensity"] = data["match_intensity"].apply(
        lambda x: normalize(x, min_val, max_val)
    )

    logger.info("Finished calculating match_intensity.")
    return data[["match_id", "match_intensity", "normalized_match_intensity"]]

def store_metrics(data, metric_name):
    """Store computed metrics in the database, ensuring updates for existing records."""
    if data.empty:
        logger.warning(f"No data available to store for {metric_name}.")
        return

    logger.info(f"Storing {metric_name} metrics in the database.")

    query = """
    INSERT INTO match_metrics (match_id, metric_name, metric_value, calculated_at)
    VALUES (%s, %s, %s, NOW())
    ON DUPLICATE KEY UPDATE metric_value = VALUES(metric_value), calculated_at = NOW();
    """

    try:
        with get_db_cursor() as (cursor, connection):
            for _, row in data.iterrows():
                # Manejar NaN como None para que sea compatible con la base de datos
                metric_value = None if pd.isna(row.iloc[-1]) else row.iloc[-1]

                try:
                    logger.info(f"Storing metric: match_id={row['match_id']}, metric_name={metric_name}, "
                                f"metric_value={metric_value}")

                    cursor.execute(query, (row["match_id"], metric_name, metric_value))
                except Exception as e:
                    # Registrar el error específico y continuar con el siguiente registro
                    logger.error(f"Error storing metric for match_id={row['match_id']}: {e}")
                    continue  # Continuar con el siguiente registro

            connection.commit()

        logger.info(f"Successfully stored {metric_name} metrics in the database.")

    except Exception as e:
        logger.error(f"Critical error storing {metric_name} metrics: {e}")
        raise

if __name__ == "__main__":
    logger.info("Starting MatchMetrics execution.")
    try:
        set_match_metrics()
        logger.info("MatchMetrics execution completed successfully.")
    except Exception as e:
        logger.error(f"Fatal error during execution: {e}")
        raise
