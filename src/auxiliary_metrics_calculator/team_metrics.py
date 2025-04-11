from team_data_fetcher import *
from team_metrics_calculator import *
from team_metrics_storage import store_metrics
from auxiliary_metrics_calculator.utils.log_config import setup_logger

# Configure logger for team metrics
logger = setup_logger('team_metrics', 'team_metrics.log')

# Define a dictionary that maps each metric to its fetching and calculating functions
METRICS_CONFIG = {
    "avg_goals_conceded": {
        "fetch_func": fetch_avg_goals_conceded,
        "calc_func": calculate_avg_goals_conceded
    },
    "team_avg_assists": {
        "fetch_func": fetch_team_avg_assists,
        "calc_func": calculate_team_avg_assists
    },
    "avg_possession": {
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
        if metric_name == "avg_goals_conceded":
            store_metrics(calculated_data[["team_id", "league_id", "goals_conceded"]], "goals_conceded")
            store_metrics(calculated_data[["team_id", "league_id", "avg_goals_conceded"]], "avg_goals_conceded")
            store_metrics(calculated_data[["team_id", "league_id", "normalized_avg_goals_conceded"]],
                          "normalized_avg_goals_conceded")

        if metric_name == "team_avg_assists":
            store_metrics(calculated_data[["team_id", "league_id", "total_assists"]], "total_assists")
            store_metrics(calculated_data[["team_id", "league_id", "team_avg_assists"]], "team_avg_assists")
            store_metrics(calculated_data[["team_id", "league_id", "normalized_team_avg_assists"]],
                          "normalized_team_avg_assists")

        if metric_name == "avg_possession":
            store_metrics(calculated_data[["team_id", "league_id", "avg_possession"]], "avg_possession")
            store_metrics(calculated_data[["team_id", "league_id", "normalized_avg_possession"]],
                          "normalized_avg_possession")

        if metric_name == "avg_shots_conceded":
            store_metrics(calculated_data[["team_id", "league_id", "avg_shots_conceded"]], "avg_shots_conceded")
            store_metrics(calculated_data[["team_id", "league_id", "normalized_avg_shots_conceded"]],
                          "normalized_avg_shots_conceded")

        if metric_name == "team_offensive_efficiency":
            store_metrics(calculated_data[["team_id", "league_id", "goals_scored"]], "goals_scored")
            store_metrics(calculated_data[["team_id", "league_id", "total_xG"]], "total_xG")
            store_metrics(calculated_data[["team_id", "league_id", "team_offensive_efficiency"]],
                          "team_offensive_efficiency")
            store_metrics(calculated_data[["team_id", "league_id", "normalized_team_offensive_efficiency"]],
                          "normalized_team_offensive_efficiency")

        if metric_name == "team_avg_progressive_passes":
            store_metrics(calculated_data[["team_id", "league_id", "total_progressive_passes"]],
                          "total_progressive_passes")
            store_metrics(calculated_data[["team_id", "league_id", "team_avg_progressive_passes"]],
                          "team_avg_progressive_passes")
            store_metrics(calculated_data[["team_id", "league_id", "normalized_team_avg_progressive_passes"]],
                          "normalized_team_avg_progressive_passes")

        if metric_name == "team_defensive_activity":
            store_metrics(calculated_data[["team_id", "league_id", "total_defensive_actions"]],
                          "total_defensive_actions")
            store_metrics(calculated_data[["team_id", "league_id", "team_defensive_activity"]],
                          "team_defensive_activity")
            store_metrics(calculated_data[["team_id", "league_id", "normalized_team_defensive_activity"]],
                          "normalized_team_defensive_activity")

        if metric_name == "team_effective_shot_ratio":
            store_metrics(calculated_data[["team_id", "league_id", "total_shots_on_target"]], "total_shots_on_target")
            store_metrics(calculated_data[["team_id", "league_id", "team_effective_shot_ratio"]],
                          "team_effective_shot_ratio")
            store_metrics(calculated_data[["team_id", "league_id", "normalized_team_effective_shot_ratio"]],
                          "normalized_team_effective_shot_ratio")

        if metric_name == "possession_efficiency":
            store_metrics(calculated_data[["team_id", "league_id", "possession_efficiency"]], "possession_efficiency")
            store_metrics(calculated_data[["team_id", "league_id", "normalized_possession_efficiency"]],
                          "normalized_possession_efficiency")

        if metric_name == "team_avg_successful_dribbles":
            store_metrics(calculated_data[["team_id", "league_id", "total_successful_dribbles"]],
                          "total_successful_dribbles")
            store_metrics(calculated_data[["team_id", "league_id", "team_avg_successful_dribbles"]],
                          "team_avg_successful_dribbles")
            store_metrics(calculated_data[["team_id", "league_id", "normalized_team_avg_successful_dribbles"]],
                          "normalized_team_avg_successful_dribbles")

        if metric_name == "team_difficulty_index":
            store_metrics(calculated_data[["team_id", "league_id", "team_difficulty_index"]], "team_difficulty_index")
            store_metrics(calculated_data[["team_id", "league_id", "normalized_team_difficulty_index"]],
                          "normalized_team_difficulty_index")

        else:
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