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
            SUM(sd.tackles + sd.blocks + sd.interceptions + sd.clearances + sd.challenges) AS total_def_actions,
            COUNT(DISTINCT m.match_id) AS total_matches
        FROM 
            stats_defensive_actions sd
        JOIN 
            stats s ON sd.stats_id = s.stats_id
        JOIN 
            matches m ON s.match_id = m.match_id
        JOIN 
            players p ON s.player_id = p.player_id
        JOIN 
            teams t ON p.team_id = t.team_id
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

    data["avg_league_def_actions"] = data.apply(
        lambda row: row["total_def_actions"] / row["total_matches"] if row["total_matches"] > 0 else 0, axis=1
    )

    min_val = float(data["avg_league_def_actions"].min())
    max_val = float(data["avg_league_def_actions"].max())

    logger.info(f"Min avg_league_def_actions: {min_val}, Max: {max_val}")

    data["normalized_league_def_actions"] = data["avg_league_def_actions"].apply(
        lambda x: normalize(x, min_val, max_val)
    )

    for _, row in data.iterrows():
        logger.info(
            f"League ID: {row['league_id']}, Raw: {row['avg_league_def_actions']}, Normalized: {row['normalized_league_def_actions']}"
        )

    return data[["league_id", "total_def_actions", "avg_league_def_actions", "normalized_league_def_actions"]]


def store_metrics(data):
    """
    Store computed metrics in the database, ensuring updates for existing records.
    Args:
        data (pd.DataFrame): DataFrame containing the metrics to store.
        metric_name (str): Name of the metric being stored.
    """
    # Verificar si el DataFrame está vacío
    if data.empty:
        logger.warning(f"No data available to store for league metrics.")
        return

    logger.info(f"Storing league metrics in the database.")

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
                for metric_name in ["total_def_actions", "avg_league_def_actions", "normalized_league_def_actions"]:
                    # Manejar NaN como None para que sea compatible con la base de datos
                    metric_value = None if pd.isna(row[metric_name]) else row[metric_name]

                    try:
                        # Registrar la acción de almacenamiento
                        logger.info(f"Storing metric: league_id={row['league_id']}, metric_name={metric_name}, "
                                    f"metric_value={metric_value}")

                        # Ejecutar la consulta SQL
                        cursor.execute(query, (row["league_id"], metric_name, metric_value))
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

def normalize(value, min_val, max_val):
    if max_val > min_val:
        epsilon = 0.1
        normalized_value = (float(value) - min_val) / (max_val - min_val)
        return epsilon + (1 - 2 * epsilon) * normalized_value
    else:
        return 0.5

if __name__ == "__main__":
    logger.info("Starting LeagueMetrics execution.")
    fetched_data = fetch_data()
    calculated_data = calculate_metrics(fetched_data)
    store_metrics(calculated_data)
    logger.info("LeagueMetrics execution completed successfully.")
