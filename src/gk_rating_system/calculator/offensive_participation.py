import math

from gk_rating_system.utils.log_config import setup_logger

# Configure logger for this module
logger = setup_logger('offensive_participation', 'offensive_participation.log')



def calculate_offensive_participation(stats, max_offensive_reference=4):
    """
    Calculate the offensive participation score for a goalkeeper based on goals and assists.

    Parameters:
    - stats: A dictionary containing the following keys:
        - goals: Number of goals scored by the goalkeeper.
        - assists: Number of assists provided by the goalkeeper.
        - max_offensive: Historical maximum value of Ofensiva for normalization.
                        If not available, a reference value will be used.
    - max_offensive_reference: Reference value for normalization if historical maximum is unavailable (default is 4).

    Returns:
    - The normalized offensive participation score.
    """
    # Weights for goals and assists
    alpha_g = 2.0  # Weight for goals
    alpha_a = 1.0  # Weight for assists

    # Calculate unified offensive score
    offensive_score = (
        alpha_g * stats["goals"] +
        alpha_a * stats["assists"]
    )

    # Normalize using logarithmic scaling
    max_offensive = stats.get("max_offensive", max_offensive_reference)
    if max_offensive > 0:
        normalized_offensive = math.log(1 + offensive_score) / math.log(1 + max_offensive)
    else:
        normalized_offensive = 0

    return normalized_offensive


def calculate_final_offensive_participation(stats, wbase=0.2, max_offensive_reference=4):
    """
    Calculate the final offensive participation score for a goalkeeper.

    Parameters:
    - stats: A dictionary containing the following keys:
        - goals: Number of goals scored by the goalkeeper.
        - assists: Number of assists provided by the goalkeeper.
        - max_offensive: Historical maximum value of Ofensiva for normalization.
                        If not available, a reference value will be used.
    - wbase: Base weight for the offensive bonus (default is 0.2).
    - max_offensive_reference: Reference value for normalization if historical maximum is unavailable (default is 4).

    Returns:
    - The final offensive participation score in [0, wbase].
    """
    # Calculate the normalized offensive participation score
    normalized_offensive = calculate_offensive_participation(stats, max_offensive_reference)

    # Calculate the final offensive participation score
    final_offensive_participation = wbase * normalized_offensive

    # Ensure the score stays within [0, wbase]
    final_offensive_participation = max(0, min(wbase, final_offensive_participation))

    return final_offensive_participation