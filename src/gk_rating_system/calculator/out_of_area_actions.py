import math

from gk_rating_system.utils.log_config import setup_logger

# Configure logger for this module
logger = setup_logger('out_of_area_actions', 'out_of_area_actions.log')


def calculate_out_of_area_actions(stats, wbase=0.45, max_distance=50.0):
    """
    Calculates the weighted score for defensive actions outside the penalty area.

    Parameters:
    - stats: A dictionary with the following keys:
        - gk_def_actions_outside_pen_area: Number of defensive actions outside the penalty area (normalized between 0 and 1).
        - gk_avg_distance_def_actions: Average distance from goal where defensive actions occur (raw value in meters).
        - rival_team_difficulty_index: Difficulty index of the opposing team (normalized between 0 and 1).
    - wbase: Base weighting factor (typically between 0.05 and 0.15).
    - max_distance: Maximum distance expected for normalization (default: 50m).

    Returns:
    - The weighted score for defensive actions outside the penalty area.
    """
    logger.info("Calculating out-of-area defensive actions score...")

    # Validate and extract values with default fallbacks
    try:
        raw_distance = stats.get("gk_avg_distance_def_actions")
        rival_difficulty = stats.get("rival_team_difficulty_index")
        def_actions = stats.get("gk_def_actions_outside_pen_area", 0.0)

        # Log extracted values
        logger.info(f"Raw values extracted: "
                    f"gk_avg_distance_def_actions={raw_distance}, "
                    f"rival_team_difficulty_index={rival_difficulty}, "
                    f"gk_def_actions_outside_pen_area={def_actions}")

        # Validate raw_distance
        if raw_distance is None or not isinstance(raw_distance, (int, float)):
            logger.error(f"Invalid value for 'gk_avg_distance_def_actions': {raw_distance}. Using default value 0.")
            raw_distance = 0.0

        # Validate rival_difficulty
        if rival_difficulty is None or not isinstance(rival_difficulty, (int, float)):
            logger.error(f"Invalid value for 'rival_team_difficulty_index': {rival_difficulty}. Using default value 0.")
            rival_difficulty = 0.0

        # Validate def_actions
        if def_actions is None or not isinstance(def_actions, (int, float)):
            logger.error(f"Invalid value for 'gk_def_actions_outside_pen_area': {def_actions}. Using default value 0.")
            def_actions = 0.0

        # Normalize distance
        normalized_distance = min(raw_distance / max_distance, 1.0)
        logger.info(f"Normalized Distance = min({raw_distance:.4f} / {max_distance}, 1.0) = {normalized_distance:.4f}")

        # Calculate weight
        weight = wbase * (normalized_distance + rival_difficulty) / 2
        logger.info(f"Weight = {wbase} * ({normalized_distance:.4f} + {rival_difficulty:.4f}) / 2 = {weight:.4f}")

        # Calculate raw score
        raw_score = def_actions * weight
        logger.info(f"Raw Score = {def_actions:.4f} * {weight:.4f} = {raw_score:.4f}")

        expected_max_score = 3.0
        log_scaled_score = math.log(1 + raw_score) / math.log(1 + expected_max_score)
        final_score = min(1.0, log_scaled_score)

        return final_score

    except Exception as e:
        logger.error(f"Unexpected error during calculation: {e}")
        logger.error(f"Stats data: {stats}")
        return 0.0  # Default value to avoid breaking the flow