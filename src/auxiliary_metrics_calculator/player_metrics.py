from auxiliary_metrics_calculator.database_connection import logger, get_db_cursor
from auxiliary_metrics_calculator.player_data_fetcher import fetch_offensive_dependency, fetch_defensive_dependency, \
    fetch_combined_dependency
from auxiliary_metrics_calculator.player_metrics_calculator import calculate_offensive_dependency, \
    calculate_defensive_dependency, calculate_combined_dependency
from auxiliary_metrics_calculator.player_metrics_storage import store_metrics
from auxiliary_metrics_calculator.utils.log_config import setup_logger

# Configure logger for player metrics
logger = setup_logger('player_metrics', 'player_metrics.log')



def set_player_metrics():
    """Fetch required data from the database and pass it to specific calculation functions."""

    """
    logger.info("Fetching data for offensive_dependency...")
    data = fetch_offensive_dependency()
    if data is not None and not data.empty:
        logger.info("Calculating offensive dependency...")
        calculated_data = calculate_offensive_dependency(data)
        store_metrics(calculated_data, "offensive_dependency")
    logger.info("Finished processing offensive_dependency.")

    logger.info("Fetching data for defensive_dependency...")
    data = fetch_defensive_dependency()
    if data is not None and not data.empty:
        logger.info("Calculating defensive dependency...")
        calculated_data = calculate_defensive_dependency(data)
        store_metrics(calculated_data, "defensive_dependency")
    logger.info("Finished processing defensive_dependency.")
"""
    logger.info("Fetching data for combined_dependency...")
    data = fetch_combined_dependency()
    if data is not None and not data.empty:
        logger.info("Calculating combined dependency...")
        calculated_data = calculate_combined_dependency(data)
        store_metrics(calculated_data, "combined_dependency")
    logger.info("Finished processing combined_dependency.")

if __name__ == "__main__":
    logger.info("Starting PlayerMetrics execution.")
    try:
        set_player_metrics()
        logger.info("PlayerMetrics execution completed successfully.")
    except Exception as e:
        logger.error(f"Fatal error during execution: {e}")
        raise
