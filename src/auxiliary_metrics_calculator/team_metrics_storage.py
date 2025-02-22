import pandas as pd

from auxiliary_metrics_calculator.database_connection import logger, get_db_cursor
from auxiliary_metrics_calculator.utils.log_config import setup_logger

# Configure logger for team metric calculator
logger = setup_logger('team_metrics_storage', 'team_metrics_storage.log')


def store_metrics(data, metric_name):
    """Store computed metrics in the database, ensuring updates for existing records."""
    if data.empty:
        logger.warning(f"No data available to store for {metric_name}.")
        return

    logger.info(f"Storing {metric_name} metrics in the database.")

    query = """
    INSERT INTO team_metrics (team_id, league_id, metric_name, metric_value, calculated_at)
    VALUES (%s, %s, %s, %s, NOW())
    ON DUPLICATE KEY UPDATE metric_value = VALUES(metric_value), calculated_at = NOW();
    """

    try:
        with get_db_cursor() as (cursor, connection):
            for _, row in data.iterrows():
                # Manejar NaN como None para que sea compatible con la base de datos
                metric_value = None if pd.isna(row.iloc[-1]) else row.iloc[-1]

                try:
                    logger.info(f"Storing metric: team_id={row['team_id']}, league_id={row['league_id']}, "
                                f"metric_name={metric_name}, metric_value={metric_value}")

                    cursor.execute(query, (row["team_id"], row["league_id"], metric_name, metric_value))
                except Exception as e:
                    # Registrar el error específico y continuar con el siguiente registro
                    logger.error(f"Error storing metric for team_id={row['team_id']}: {e}")
                    continue  # Continuar con el siguiente registro

            connection.commit()

        logger.info(f"Successfully stored {metric_name} metrics in the database.")

    except Exception as e:
        logger.error(f"Critical error storing {metric_name} metrics: {e}")
        raise
