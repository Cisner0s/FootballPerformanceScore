from gk_rating_system.utils.log_config import setup_logger

# Configure logger for this module
logger = setup_logger('discipline', 'discipline.log')

def calculate_indiscipline_penalty(stats, max_indiscipline_reference=10):
    """
    Calculate the penalty for indiscipline based on yellow cards, red cards, and fouls committed.

    Parameters:
    - stats: A dictionary containing the following keys:
        - yellow_cards: Number of yellow cards received by the goalkeeper.
        - red_cards: Number of red cards received by the goalkeeper.
        - fouls_committed: Number of fouls committed by the goalkeeper.
        - max_indiscipline: Historical maximum value of Indisciplina for normalization.
                           If not available, a reference value will be used.
    - max_indiscipline_reference: Reference value for normalization if historical maximum is unavailable (default is 10).

    Returns:
    - The normalized penalty for indiscipline.
    """
    # Adjusted weights for each type of indiscipline
    alpha_y = 2.0  # Weight for yellow cards
    alpha_r = 6.0  # Weight for red cards (severely penalized)
    alpha_f = 1.0  # Weight for fouls committed

    # Calculate unified indiscipline score
    indiscipline = (
        alpha_y * stats["yellow_cards"] +
        alpha_r * stats["red_cards"] +
        alpha_f * stats["fouls_committed"]
    )

    # Normalize using historical maximum or reference value
    max_indiscipline = stats.get("max_indiscipline", max_indiscipline_reference)
    if max_indiscipline > 0:
        normalized_indiscipline = indiscipline / max_indiscipline
    else:
        normalized_indiscipline = 0

    return normalized_indiscipline


def calculate_discipline(stats, wbase=0.15, match_intensity=0.5, max_indiscipline_reference=10):
    """
    Calculate the final discipline score for a goalkeeper, considering indiscipline penalties
    and optionally adjusting for match intensity.

    Parameters:
    - stats: A dictionary containing the following keys:
        - yellow_cards: Number of yellow cards received by the goalkeeper.
        - red_cards: Number of red cards received by the goalkeeper.
        - fouls_committed: Number of fouls committed by the goalkeeper.
        - max_indiscipline: Historical maximum value of Indisciplina for normalization.
                           If not available, a reference value will be used.
    - wbase: Base weight for the discipline penalty (default is 0.15).
    - match_intensity: Match intensity factor (value between 0 and 1). Higher values indicate higher intensity.
    - max_indiscipline_reference: Reference value for normalization if historical maximum is unavailable (default is 10).

    Returns:
    - The final discipline score in [0, 1] (higher values indicate better discipline).
    """
    # Calculate the penalty for indiscipline
    indiscipline_penalty = calculate_indiscipline_penalty(stats, max_indiscipline_reference)

    # Adjust penalty based on match intensity
    intensity_adjustment = 1 + (1 - match_intensity)
    adjusted_penalty = indiscipline_penalty * intensity_adjustment

    # Apply base weight to calculate the discipline penalty
    discipline_penalty = wbase * adjusted_penalty

    # Final discipline score
    discipline_score = 1 - discipline_penalty

    # Ensure the score stays within [0, 1]
    discipline_score = max(0, min(1, discipline_score))

    return discipline_score