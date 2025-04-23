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
    logger.info("Calculating offensive participation...")

    alpha_g = 2.0  # Weight for goals
    alpha_a = 1.0  # Weight for assists

    goals = stats.get("goals", 0)
    assists = stats.get("assists", 0)
    max_offensive = stats.get("max_offensive", max_offensive_reference)

    logger.info(f"Inputs - Goals: {goals}, Assists: {assists}, Max Offensive: {max_offensive}")

    offensive_score = alpha_g * goals + alpha_a * assists
    logger.info(f"Unified Offensive Score = {alpha_g}*{goals} + {alpha_a}*{assists} = {offensive_score:.4f}")

    if max_offensive > 0:
        normalized_offensive = math.log(1 + offensive_score) / math.log(1 + max_offensive)
        logger.info(
            f"Normalized Offensive = log(1 + {offensive_score}) / log(1 + {max_offensive}) = {normalized_offensive:.4f}"
        )
    else:
        normalized_offensive = 0
        logger.info("max_offensive is zero or invalid. Normalized offensive set to 0.")

    return normalized_offensive


def calculate_final_offensive_participation(stats, wbase=1, max_offensive_reference=4):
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
    logger.info("Calculating final offensive participation score...")

    normalized_offensive = calculate_offensive_participation(stats, max_offensive_reference)

    final_score = wbase * normalized_offensive
    logger.info(f"Final Score = {wbase} * {normalized_offensive:.4f} = {final_score:.4f}")

    final_score = max(0, min(wbase, final_score))
    logger.info(f"Clamped Final Offensive Participation Score = {final_score:.4f}")

    return final_score