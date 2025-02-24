import pandas as pd
from auxiliary_metrics_calculator.database_connection import logger, get_db_cursor
from auxiliary_metrics_calculator.utils.log_config import setup_logger

# Configure logger for player metrics
logger = setup_logger('player_metrics_storage', 'player_metrics_storage.log')

def store_metrics(data, metric_name):
    """Store computed metrics in the database, ensuring updates for existing records."""
    if data.empty:
        logger.warning(f"No data available to store for {metric_name}.")
        return

    logger.info(f"Storing {metric_name} metrics in the database.")

    query = """
    INSERT INTO player_metrics (player_id, match_id, metric_name, metric_value, calculated_at)
    VALUES (%s, %s, %s, %s, NOW())
    ON DUPLICATE KEY UPDATE metric_value = VALUES(metric_value), calculated_at = NOW();
    """

    try:
        with get_db_cursor() as (cursor, connection):
            for _, row in data.iterrows():
                metric_value = None if pd.isna(row.iloc[-1]) else row.iloc[-1]

                try:
                    logger.info(f"Storing metric: player_id={row['player_id']}, match_id={row['match_id']}, "
                                f"metric_name={metric_name}, metric_value={metric_value}")

                    cursor.execute(query, (row["player_id"], row["match_id"], metric_name, metric_value))
                except Exception as e:
                    logger.error(f"Error storing metric for player_id={row['player_id']}: {e}")
                    continue

            connection.commit()

        logger.info(f"Successfully stored {metric_name} metrics in the database.")

    except Exception as e:
        logger.error(f"Critical error storing {metric_name} metrics: {e}")
        raise