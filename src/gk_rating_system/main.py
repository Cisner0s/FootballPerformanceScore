# Import necessary modules
from gk_rating_system.data.gk_data_fetcher import fetch_goalkeeper_stats, fetch_all_matches, fetch_goalkeepers_for_match
from gk_rating_system.calculator.final_score import calculate_goalkeeper_score
from gk_rating_system.data.gk_rating_storage import store_goalkeeper_ratings
from gk_rating_system.utils.log_config import setup_logger

# Configure the main logger
logger = setup_logger('main', 'main.log')

# Define the evaluation metrics with their fetch and calculation functions
GK_RATING_CONFIG = {
    "goalkeeper": {
        "calc_func": lambda stats: calculate_goalkeeper_score(stats, "goalkeeper")
    },
    "sweeper_keeper": {
        "calc_func": lambda stats: calculate_goalkeeper_score(stats, "sweeper_keeper")
    }
}


def process_goalkeeper_ratings():
    """
    Executes the rating calculation process for all goalkeepers in each match.
    """
    logger.info("Starting goalkeeper rating calculations.")
    matches = fetch_all_matches()

    for match_id in matches:
        logger.info(f"Processing match {match_id}...")
        goalkeepers = fetch_goalkeepers_for_match(match_id)

        for player_id in goalkeepers:
            logger.info(f"Fetching data for goalkeeper {player_id} in match {match_id}...")
            stats = fetch_goalkeeper_stats(player_id, match_id)

            if stats is None:
                logger.warning(f"No statistics available for goalkeeper {player_id}.")
                continue

            # Process the rating for each goalkeeper profile
            for profile, config in GK_RATING_CONFIG.items():
                try:
                    final_score, scores = config["calc_func"](stats)

                    if final_score is not None:
                        store_goalkeeper_ratings(player_id, match_id, scores, final_score, profile)
                        logger.info(f"Rating saved for profile {profile}: {final_score:.2f}")
                    else:
                        logger.warning(f"Could not calculate rating for profile {profile}.")

                except Exception as e:
                    logger.error(f"Error processing rating for profile {profile}: {e}")

    logger.info("Process completed.")


if __name__ == "__main__":
    try:
        process_goalkeeper_ratings()
    except Exception as e:
        logger.error(f"Fatal error during execution: {e}")
        raise