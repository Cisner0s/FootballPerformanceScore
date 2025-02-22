from team_data_fetcher import *
from team_metrics_calculator import *
from team_metrics_storage import store_metrics

# Configure logger for team metrics
logger = setup_logger('team_metrics', 'team_metrics.log')


class TeamMetrics:
    """
    Class for calculating team-level auxiliary metrics.
    """

    def fetch_data(self):
        """Fetch required data from the database and pass it to specific calculation functions."""
        logger.info("Fetching data for avg_goals_conceded...")
        data = fetch_avg_goals_conceded()
        if data is not None and not data.empty:
            logger.info("Calculating average goals conceded...")
            calculated_data = calculate_avg_goals_conceded(data)
            store_metrics(calculated_data, "avg_goals_conceded")
        logger.info("Finished processing avg_goals_conceded.")

        logger.info("Fetching data for team_avg_assists...")
        data = fetch_team_avg_assists()
        if data is not None and not data.empty:
            logger.info("Calculating team average assists...")
            calculated_data = calculate_team_avg_assists(data)
            store_metrics(calculated_data, "team_avg_assists")
        logger.info("Finished processing team_avg_assists.")

        logger.info("Fetching data for team_avg_possession...")
        data = fetch_team_avg_possession()
        if data is not None and not data.empty:
            logger.info("Calculating team average possession...")
            calculated_data = calculate_team_avg_possession(data)
            store_metrics(calculated_data, "team_avg_possession")
        logger.info("Finished processing team_avg_possession.")

        logger.info("Fetching data for avg_shots_conceded...")
        data = fetch_avg_shots_conceded()
        if data is not None and not data.empty:
            logger.info("Calculating average shots conceded...")
            calculated_data = calculate_avg_shots_conceded(data)
            store_metrics(calculated_data, "avg_shots_conceded")
        logger.info("Finished processing avg_shots_conceded.")

        logger.info("Fetching data for team_offensive_efficiency...")
        data = fetch_team_offensive_efficiency()
        if data is not None and not data.empty:
            logger.info("Calculating team offensive efficiency...")
            calculated_data = calculate_team_offensive_efficiency(data)
            store_metrics(calculated_data, "team_offensive_efficiency")
        logger.info("Finished processing team_offensive_efficiency.")

        logger.info("Fetching data for team_avg_progressive_passes...")
        data = fetch_team_avg_progressive_passes()
        if data is not None and not data.empty:
            logger.info("Calculating team average progressive passes...")
            calculated_data = calculate_team_avg_progressive_passes(data)
            store_metrics(calculated_data, "team_avg_progressive_passes")
        logger.info("Finished processing team_avg_progressive_passes.")

        logger.info("Fetching data for team_defensive_activity...")
        data = fetch_team_defensive_activity()
        if data is not None and not data.empty:
            logger.info("Calculating team defensive activity...")
            calculated_data = calculate_team_defensive_activity(data)
            store_metrics(calculated_data, "team_defensive_activity")
        logger.info("Finished processing team_defensive_activity.")

        logger.info("Fetching data for team_effective_shot_ratio...")
        data = fetch_team_effective_shot_ratio()
        if data is not None and not data.empty:
            logger.info("Calculating team effective shot ratio...")
            calculated_data = calculate_team_effective_shot_ratio(data)
            store_metrics(calculated_data, "team_effective_shot_ratio")
        logger.info("Finished processing team_effective_shot_ratio.")

        logger.info("Fetching data for possession_efficiency...")
        data = fetch_possession_efficiency()
        if data is not None and not data.empty:
            logger.info("Calculating possession efficiency...")
            calculated_data = calculate_possession_efficiency(data)
            store_metrics(calculated_data, "possession_efficiency")
        logger.info("Finished processing possession_efficiency.")

        logger.info("Fetching data for team_avg_successful_dribbles...")
        data = fetch_team_avg_successful_dribbles()
        if data is not None and not data.empty:
            logger.info("Calculating team average successful dribbles...")
            calculated_data = calculate_team_avg_successful_dribbles(data)
            store_metrics(calculated_data, "team_avg_successful_dribbles")
        logger.info("Finished processing team_avg_successful_dribbles.")

        logger.info("Fetching data for team_difficulty_index...")
        data = fetch_team_difficulty_index()
        if data is not None and not data.empty:
            logger.info("Calculating team difficulty index...")
            calculated_data = calculate_team_difficulty_index(data)
            store_metrics(calculated_data, "team_difficulty_index")
        logger.info("Finished processing team_difficulty_index.")


if __name__ == "__main__":
    logger.info("Starting TeamMetrics execution.")
    try:
        metrics = TeamMetrics()
        metrics.fetch_data()
        logger.info("TeamMetrics execution completed successfully.")
    except Exception as e:
        logger.error(f"Fatal error during execution: {e}")
        raise
