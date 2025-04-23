from decimal import Decimal

import numpy as np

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

role_id_map = {
    "goalkeeper": 1,
    "sweeper_keeper": 2
}

def process_goalkeeper_ratings():
    """
    Executes the rating calculation process for all goalkeepers in each match.
    """
    logger.info("Starting goalkeeper rating calculations.")
    matches = fetch_all_matches()
    all_results = []

    for match_id in matches:
        logger.info(f"Processing match {match_id}...")
        goalkeepers = fetch_goalkeepers_for_match(match_id)

        for gk in goalkeepers:
            player_id = gk["player_id"]

            logger.info(f"Fetching data for goalkeeper {player_id} in match {match_id}...")

            stats = fetch_goalkeeper_stats(player_id, match_id)
            # Convert all Decimal values to float
            for key, value in stats.items():
                if isinstance(value, Decimal):
                    stats[key] = float(value)
                elif value is None:
                    stats[key] = None

            # Process the rating for each goalkeeper profile
            for profile, config in GK_RATING_CONFIG.items():
                try:
                    final_score, scores = config["calc_func"](stats)

                    if final_score is not None:
                        all_results.append({
                            "player_id": player_id,
                            "role_id": role_id_map[profile],
                            "match_id": match_id,
                            "raw_score": final_score,
                            "ratings": scores
                        })
                    else:
                        logger.warning(f"No rating for player {player_id}, match {match_id}, profile {profile}")

                except Exception as e:
                    logger.error(f"Error processing rating for profile {profile}: {e}")

    if not all_results:
        logger.warning("No ratings to normalize.")
        return

    # Normalization of scores in range [4, 9.9]
    normalized_results = normalize_scores(all_results)

    for result in normalized_results:
        store_goalkeeper_ratings(
            result["player_id"],
            result["role_id"],
            result["match_id"],
            result["ratings"],
            result["normalized_score"]
        )

    logger.info("Goalkeeper rating process completed.")

def normalize_scores(results, min_val=4, max_val=9.9):
    if not results:
        logger.info("No results provided for normalization.")
        return []

    raw_scores = np.array([r["raw_score"] for r in results])
    p1 = np.percentile(raw_scores, 1)
    p99 = np.percentile(raw_scores, 99)
    logger.info(f"Using percentile normalization: p1={p1:.4f}, p99={p99:.4f}")

    for r in results:
        raw = r["raw_score"]
        clamped = max(p1, min(p99, raw))
        normalized = round(min_val + ((clamped - p1) / (p99 - p1)) * (max_val - min_val), 2)
        r["normalized_score"] = normalized
        logger.info(f"Player {r['player_id']} - Raw: {raw:.4f} → Clamped: {clamped:.4f} → Normalized: {normalized:.2f}")

    return results

"""
The other form of normalization is this one, less dispersion in the values, but only one max and one min.

def normalize_scores(results, min_val=4, max_val=9.9):
    
    Receives a list of results with 'raw_score' and returns the same results with the 'normalized_score' field scaled to [4, 9.9].
    
    if not results:
        logger.info("No results provided for normalization.")
        return []

    # Extract raw scores
    raw_scores = [r["raw_score"] for r in results]
    min_score = min(raw_scores)
    max_score = max(raw_scores)

    logger.info(f"Normalization parameters: min_val={min_val}, max_val={max_val}, min_score={min_score}, max_score={max_score}")

    for r in results:
        player_id = r["player_id"]
        role_id = r["role_id"]
        raw_score = r["raw_score"]

        if max_score > min_score:
            normalized_score = round(
                min_val + ((raw_score - min_score) / (max_score - min_score)) * (max_val - min_val),
                2
            )
            r["normalized_score"] = normalized_score
            logger.info(f"Player ID: {player_id}, Role ID: {role_id} - Raw Score: {raw_score:.4f} -> Normalized Score: {normalized_score:.4f}")
        else:
            normalized_score = round((min_val + max_val) / 2, 2)
            r["normalized_score"] = normalized_score
            logger.info(f"Player ID: {player_id}, Role ID: {role_id} - Raw Score: {raw_score:.4f} -> Normalized Score: {normalized_score:.4f} (Constant due to no score range)")

    logger.info("Normalization completed successfully.")
    return results
"""

if __name__ == "__main__":
    try:
        process_goalkeeper_ratings()
    except Exception as e:
        logger.error(f"Fatal error during execution: {e}")
        raise