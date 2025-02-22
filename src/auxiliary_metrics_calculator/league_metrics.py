import pandas as pd

from auxiliary_metrics_calculator.database_connection import logger, get_db_cursor
from auxiliary_metrics_calculator.utils.log_config import setup_logger

# Configure logger for league metrics
logger = setup_logger('league_metrics', 'league_metrics.log')


def fetch_data():
    """
    Fetch total defensive actions recorded in league matches.
    """
    logger.info("Fetching league defensive actions from the database.")
    query = """
        SELECT 
        l.league_id, 
        SUM(DISTINCT sd.tackles + sd.blocks + sd.interceptions + sd.clearances + sd.challenges) AS total_def_actions,
        COUNT(DISTINCT m.match_id) AS total_matches,
        SUM(DISTINCT sd.tackles + sd.blocks + sd.interceptions + sd.clearances + sd.challenges) / COUNT(DISTINCT m.match_id) AS avg_def_actions_per_match
        FROM 
            stats_defensive_actions sd
        JOIN 
            stats s ON sd.stats_id = s.stats_id
        JOIN 
            matches m ON s.match_id = m.match_id
        JOIN 
            (
                SELECT DISTINCT t.team_id, t.league_id
                FROM teams t
            ) t ON m.home_team_id = t.team_id OR m.away_team_id = t.team_id
        JOIN 
            leagues l ON t.league_id = l.league_id
        GROUP BY 
            l.league_id;
    """
    with get_db_cursor() as (cursor, _):
        try:
            cursor.execute(query)
            result = cursor.fetchall()
            if result:
                data = pd.DataFrame(result, columns=["league_id", "total_def_actions", "total_matches"])
                logger.info(f"Successfully retrieved {len(data)} league defensive actions records.")
                return data
            else:
                logger.warning("No data fetched for match_pressure.")
                return pd.DataFrame(columns=["league_id", "total_def_actions", "total_matches"])
        except Exception as e:
            logger.error(f"Error retrieving league defensive actions: {e}")
            raise

def calculate_metrics(data):
    """
    Compute league-level defensive actions metric.
    """
    logger.info("Calculating league-level defensive actions metric.")
    for _, row in data.iterrows():
        logger.info(
            f"Calculating for League ID: {row['league_id']}, Total Actions: {row['total_def_actions']}, Total Matches: {row['total_matches']}")

    data["league_def_actions"] = data.apply(
        lambda row: row["total_def_actions"] / row["total_matches"] if row["total_matches"] > 0 else 0, axis=1
    )

    for _, row in data.iterrows():
        logger.info(
            f"Computed League ID: {row['league_id']}, League Defensive Actions: {row['league_def_actions']}")

    return data[["league_id", "league_def_actions"]]

def store_metrics(data, metric_name):
    """
    Store computed metrics in the database, ensuring updates for existing records.
    Args:
        data (pd.DataFrame): DataFrame containing the metrics to store.
        metric_name (str): Name of the metric being stored.
    """
    # Verificar si el DataFrame está vacío
    if data.empty:
        logger.warning(f"No data available to store for {metric_name}.")
        return

    logger.info(f"Storing {metric_name} metrics in the database.")

    # Consulta SQL para insertar o actualizar métricas
    query = """
       INSERT INTO league_metrics (league_id, metric_name, metric_value, calculated_at)
       VALUES (%s, %s, %s, NOW())
       ON DUPLICATE KEY UPDATE metric_value = VALUES(metric_value), calculated_at = NOW();
       """

    try:
        # Usar el contexto de base de datos para manejar la conexión y el cursor
        with get_db_cursor() as (cursor, connection):
            for _, row in data.iterrows():
                # Manejar NaN como None para que sea compatible con la base de datos
                metric_value = None if pd.isna(row[metric_name]) else row[metric_name]

                try:
                    # Registrar la acción de almacenamiento
                    logger.info(f"Storing metric: league_id={row['league_id']}, league_def_actions, "
                                f"metric_value={metric_value}")

                    # Ejecutar la consulta SQL
                    cursor.execute(query, (row["league_id"], "league_def_actions", row["league_def_actions"]))
                except Exception as e:
                    # Registrar el error específico y continuar con el siguiente registro
                    logger.error(f"Error storing metric for league_id={row['league_id']}: {e}")
                    continue  # Continuar con el siguiente registro

            # Confirmar los cambios en la base de datos
            connection.commit()

        logger.info(f"Successfully stored {metric_name} metrics in the database.")
    except Exception as e:
        # Registrar errores críticos
        logger.error(f"Critical error storing {metric_name} metrics: {e}")
        raise

if __name__ == "__main__":
    logger.info("Starting LeagueMetrics execution.")
    fetched_data = fetch_data()
    calculated_data = calculate_metrics(fetched_data)
    store_metrics(calculated_data, "league_def_actions")
    logger.info("LeagueMetrics execution completed successfully.")
