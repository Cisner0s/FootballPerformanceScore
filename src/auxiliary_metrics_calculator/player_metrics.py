from auxiliary_metrics_calculator.database_connection import logger, get_db_cursor
from auxiliary_metrics_calculator.player_data_fetcher import fetch_offensive_dependency, fetch_defensive_dependency, \
    fetch_combined_dependency, fetch_saving_performance, fetch_aerial_dominance, fetch_defensive_reading, \
    fetch_final_third_activity
from auxiliary_metrics_calculator.player_metrics_calculator import calculate_offensive_dependency, \
    calculate_defensive_dependency, calculate_combined_dependency, calculate_saving_performance, \
    calculate_aerial_dominance, calculate_defensive_reading, calculate_final_third_activity
from auxiliary_metrics_calculator.player_metrics_storage import store_metrics
from auxiliary_metrics_calculator.utils.log_config import setup_logger

# Configure logger for player metrics
logger = setup_logger('player_metrics', 'player_metrics.log')



def set_player_metrics():
    """Fetch required data from the database and pass it to specific calculation functions."""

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

    logger.info("Fetching data for combined_dependency...")
    data = fetch_combined_dependency()
    if data is not None and not data.empty:
        logger.info("Calculating combined dependency...")
        calculated_data = calculate_combined_dependency(data)
        store_metrics(calculated_data, "combined_dependency")
    logger.info("Finished processing combined_dependency.")

    logger.info("Fetching data for saving_performance...")
    data = fetch_saving_performance()
    if data is not None and not data.empty:
        logger.info("Calculating saving performance...")
        calculated_data = calculate_saving_performance(data)
        store_metrics(calculated_data, "saving_performance")
    logger.info("Finished processing saving_performance.")

    logger.info("Fetching data for aerial_dominance...")
    data = fetch_aerial_dominance()
    if data is not None and not data.empty:
        logger.info("Calculating aerial dominance...")
        calculated_data = calculate_aerial_dominance(data)
        store_metrics(calculated_data, "aerial_dominance")
    logger.info("Finished processing aerial_dominance.")

    logger.info("Fetching data for defensive_reading...")
    data = fetch_defensive_reading()
    if data is not None and not data.empty:
        logger.info("Calculating defensive reading...")
        calculated_data = calculate_defensive_reading(data)
        store_metrics(calculated_data, "defensive_reading")
    logger.info("Finished processing defensive_reading.")

    logger.info("Fetching data for final_third_activity...")
    data = fetch_final_third_activity()
    if data is not None and not data.empty:
        logger.info("Calculating final third activity...")
        calculated_data = calculate_final_third_activity(data)
        store_metrics(calculated_data, "final_third_activity")
    logger.info("Finished processing final_third_activity.")

if __name__ == "__main__":
    logger.info("Starting PlayerMetrics execution.")
    try:
        set_player_metrics()
        logger.info("PlayerMetrics execution completed successfully.")
    except Exception as e:
        logger.error(f"Fatal error during execution: {e}")
        raise
