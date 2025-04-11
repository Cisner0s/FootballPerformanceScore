from auxiliary_metrics_calculator.database_connection import logger, get_db_cursor
from auxiliary_metrics_calculator.player_data_fetcher import (
    fetch_offensive_dependency, fetch_defensive_dependency, fetch_combined_dependency,
    fetch_saving_performance, fetch_aerial_dominance, fetch_defensive_reading, fetch_final_third_activity
)
from auxiliary_metrics_calculator.player_metrics_calculator import (
    calculate_offensive_dependency, calculate_defensive_dependency, calculate_combined_dependency,
    calculate_saving_performance, calculate_aerial_dominance, calculate_defensive_reading,
    calculate_final_third_activity
)
from auxiliary_metrics_calculator.player_metrics_storage import store_metrics
from auxiliary_metrics_calculator.utils.log_config import setup_logger

# Configure logger for player metrics
logger = setup_logger('player_metrics', 'player_metrics.log')

# Define a dictionary mapping each metric to its fetch and calculation functions
METRICS_CONFIG = {
    "offensive_dependency": {
        "fetch_func": fetch_offensive_dependency,
        "calc_func": calculate_offensive_dependency
    },
    "defensive_dependency": {
        "fetch_func": fetch_defensive_dependency,
        "calc_func": calculate_defensive_dependency
    },
    "combined_dependency": {
        "fetch_func": fetch_combined_dependency,
        "calc_func": calculate_combined_dependency
    },
        "saving_performance": {
        "fetch_func": fetch_saving_performance,
        "calc_func": calculate_saving_performance
    },
    "aerial_dominance": {
        "fetch_func": fetch_aerial_dominance,
        "calc_func": calculate_aerial_dominance
    },
    "defensive_reading": {
        "fetch_func": fetch_defensive_reading,
        "calc_func": calculate_defensive_reading
    },
    "final_third_activity": {
        "fetch_func": fetch_final_third_activity,
        "calc_func": calculate_final_third_activity
    }
}


def fetch_and_process_metric(metric_name, metric_config):
    """
    Fetch data for a specific metric, calculate it, and store the results.

    Args:
        metric_name (str): The name of the metric being processed.
        metric_config (dict): A dictionary containing the fetch and calculation functions.
    """
    logger.info(f"Fetching data for {metric_name}...")
    data = metric_config["fetch_func"]()
    if data is not None and not data.empty:
        logger.info(f"Calculating {metric_name}...")
        calculated_data = metric_config["calc_func"](data)
        if metric_name == "offensive_dependency":
            store_metrics(calculated_data[["player_id", "match_id", "offensive_dependency"]], "offensive_dependency")
            store_metrics(calculated_data[["player_id", "match_id", "normalized_offensive_dependency"]],
                          "normalized_offensive_dependency")

        if metric_name == "defensive_dependency":
            store_metrics(calculated_data[["player_id", "match_id", "defensive_dependency"]], "defensive_dependency")
            store_metrics(calculated_data[["player_id", "match_id", "normalized_defensive_dependency"]],
                          "normalized_defensive_dependency")

        if metric_name == "combined_dependency":
            store_metrics(calculated_data[["player_id", "match_id", "combined_dependency"]], "combined_dependency")
            store_metrics(calculated_data[["player_id", "match_id", "normalized_combined_dependency"]],
                          "normalized_combined_dependency")

        if metric_name == "saving_performance":
            store_metrics(calculated_data[["player_id", "match_id", "saving_performance"]], "saving_performance")
            store_metrics(calculated_data[["player_id", "match_id", "normalized_saving_performance"]],
                          "normalized_saving_performance")

        if metric_name == "aerial_dominance":
            store_metrics(calculated_data[["player_id", "match_id", "aerial_dominance"]], "aerial_dominance")
            store_metrics(calculated_data[["player_id", "match_id", "normalized_aerial_dominance"]],
                          "normalized_aerial_dominance")

        if metric_name == "defensive_reading":
            store_metrics(calculated_data[["player_id", "match_id", "defensive_reading"]], "defensive_reading")
            store_metrics(calculated_data[["player_id", "match_id", "normalized_defensive_reading"]],
                          "normalized_defensive_reading")

        if metric_name == "final_third_activity":
            store_metrics(calculated_data[["player_id", "match_id", "final_third_activity"]], "final_third_activity")
            store_metrics(calculated_data[["player_id", "match_id", "normalized_final_third_activity"]],
                          "normalized_final_third_activity")

        else:
            store_metrics(calculated_data, metric_name)
    logger.info(f"Finished processing {metric_name}.")


def set_player_metrics():
    """
    Start the process of filling player metrics in the database.
    """
    for metric_name, metric_config in METRICS_CONFIG.items():
        try:
            fetch_and_process_metric(metric_name, metric_config)
        except Exception as e:
            logger.error(f"Error processing {metric_name}: {e}")
            raise


if __name__ == "__main__":
    logger.info("Starting PlayerMetrics execution.")
    try:
        set_player_metrics()
        logger.info("PlayerMetrics execution completed successfully.")
    except Exception as e:
        logger.error(f"Fatal error during execution: {e}")
        raise