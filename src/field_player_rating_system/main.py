from decimal import Decimal
import numpy as np
import pandas as pd

from field_player_rating_system.data.fp_data_fetcher import (
    fetch_all_matches,
    fetch_field_players_for_match,
    fetch_field_player_stats,
    fetch_positions_for_player_match,
    fetch_roles_for_position
)
from field_player_rating_system.calculator.final_score import calculate_field_player_score
from field_player_rating_system.data.fp_rating_storage import store_field_player_ratings
from field_player_rating_system.config.weights_config import ROLE_WEIGHTS
from field_player_rating_system.utils.log_config import setup_logger

logger = setup_logger('main', 'main_field_players.log')

ROLE_NAME_MAP = {idx + 3: role for idx, role in enumerate(ROLE_WEIGHTS.keys())}
ROLE_ID_MAP = {role: idx + 3 for idx, role in enumerate(ROLE_WEIGHTS.keys())}

def process_field_player_ratings():
    logger.info("Starting field player rating process.")
    matches = fetch_all_matches()
    all_results = []

    for match_id in matches:
        logger.info(f"Processing match {match_id}...")
        players = fetch_field_players_for_match(match_id)

        for player in players:
            player_id = player["player_id"]

            logger.info(f"Fetching stats for player {player_id} in match {match_id}...")
            stats = fetch_field_player_stats(player_id, match_id)

            """
            df = pd.DataFrame([stats])
            with pd.option_context('display.max_rows', None, 'display.max_columns', None):
                print(df.T)
            """

            for k, v in stats.items():
                if isinstance(v, Decimal):
                    stats[k] = float(v)

            positions = fetch_positions_for_player_match(player_id, match_id)
            logger.info(f"Positions for player {player_id}: {positions}")

            roles_to_calculate = set()
            for position in positions:
                possible_roles = fetch_roles_for_position(position)
                for role_id in possible_roles:
                    role_name = ROLE_NAME_MAP.get(role_id)
                    if role_name in ROLE_WEIGHTS:
                        roles_to_calculate.add(role_name)
                    else:
                        logger.warning(
                            f"Role ID '{role_id}' from position '{position}' is not defined in ROLE_WEIGHTS.")

            logger.info(f"Roles to calculate for player {player_id}: {roles_to_calculate}")

            for role in roles_to_calculate:
                final_score, metric_scores = calculate_field_player_score(stats, role)
                if final_score is None:
                    logger.warning(f"Skipped role {role} for player {player_id} in match {match_id}.")
                    continue

                all_results.append({
                    "player_id": player_id,
                    "match_id": match_id,
                    "role_id": ROLE_ID_MAP.get(role, 0),
                    "raw_score": final_score,
                    "ratings": metric_scores
                })

    if not all_results:
        logger.warning("No field player ratings generated.")
        return

    normalized_results = normalize_scores(all_results)

    for result in normalized_results:
        store_field_player_ratings(
            result["player_id"],
            result["role_id"],
            result["match_id"],
            result["ratings"],
            result["normalized_score"]
        )

    logger.info("Field player rating process completed.")

def normalize_scores(results, min_val=4, max_val=9.9):
    if not results:
        logger.info("No results provided for normalization.")
        return []

    raw_scores = np.array([r["raw_score"] for r in results])
    p1 = np.percentile(raw_scores, 1)
    p99 = np.percentile(raw_scores, 99)
    logger.info(f"Normalization bounds: p1={p1:.4f}, p99={p99:.4f}")

    for r in results:
        raw = r["raw_score"]
        clamped = max(p1, min(p99, raw))
        normalized = round(min_val + ((clamped - p1) / (p99 - p1)) * (max_val - min_val), 2)
        r["normalized_score"] = normalized
        logger.info(f"Player {r['player_id']} → Raw: {raw:.4f} → Normalized: {normalized:.2f}")

    return results

if __name__ == "__main__":
    try:
        process_field_player_ratings()
    except Exception as e:
        logger.error(f"Fatal error during execution: {e}")
        raise
