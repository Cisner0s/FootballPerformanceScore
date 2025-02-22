from team_data_fetcher import *
from team_metrics_calculator import *
from team_metrics_storage import store_metrics

# Configure logger for team metrics
logger = setup_logger('team_metrics', 'team_metrics.log')

# Definir un diccionario que mapea cada métrica a sus funciones de obtención y cálculo
METRICS_CONFIG = {
    "avg_goals_conceded": {
        "fetch_func": fetch_avg_goals_conceded,
        "calc_func": calculate_avg_goals_conceded
    },
    "team_avg_assists": {
        "fetch_func": fetch_team_avg_assists,
        "calc_func": calculate_team_avg_assists
    },
    "team_avg_possession": {
        "fetch_func": fetch_team_avg_possession,
        "calc_func": calculate_team_avg_possession
    },
    "avg_shots_conceded": {
        "fetch_func": fetch_avg_shots_conceded,
        "calc_func": calculate_avg_shots_conceded
    },
    "team_offensive_efficiency": {
        "fetch_func": fetch_team_offensive_efficiency,
        "calc_func": calculate_team_offensive_efficiency
    },
    "team_avg_progressive_passes": {
        "fetch_func": fetch_team_avg_progressive_passes,
        "calc_func": calculate_team_avg_progressive_passes
    },
    "team_defensive_activity": {
        "fetch_func": fetch_team_defensive_activity,
        "calc_func": calculate_team_defensive_activity
    },
    "team_effective_shot_ratio": {
        "fetch_func": fetch_team_effective_shot_ratio,
        "calc_func": calculate_team_effective_shot_ratio
    },
    "possession_efficiency": {
        "fetch_func": fetch_possession_efficiency,
        "calc_func": calculate_possession_efficiency
    },
    "team_avg_successful_dribbles": {
        "fetch_func": fetch_team_avg_successful_dribbles,
        "calc_func": calculate_team_avg_successful_dribbles
    },
    "team_difficulty_index": {
        "fetch_func": fetch_team_difficulty_index,
        "calc_func": calculate_team_difficulty_index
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
        store_metrics(calculated_data, metric_name)
    logger.info(f"Finished processing {metric_name}.")


def set_auxiliary_metrics():
    """
    Start the process of filling auxiliary metrics in the database.
    """
    for metric_name, metric_config in METRICS_CONFIG.items():
        try:
            fetch_and_process_metric(metric_name, metric_config)
        except Exception as e:
            logger.error(f"Error processing {metric_name}: {e}")
            raise


if __name__ == "__main__":
    logger.info("Starting TeamMetrics execution.")
    try:
        set_auxiliary_metrics()
        logger.info("TeamMetrics execution completed successfully.")
    except Exception as e:
        logger.error(f"Fatal error during execution: {e}")
        raise