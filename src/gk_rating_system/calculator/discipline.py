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
    logger.info("Calculating indiscipline penalty...")

    yellow_cards = stats.get("yellow_cards", 0)
    red_cards = stats.get("red_cards", 0)
    fouls_committed = stats.get("fouls_committed", 0)

    logger.info(f"Inputs - Yellow Cards: {yellow_cards}, Red Cards: {red_cards}, Fouls Committed: {fouls_committed}")

    # Adjusted weights for each type of indiscipline
    alpha_y = 3.0  # Weight for yellow cards
    alpha_r = 6.0  # Weight for red cards (severely penalized)
    alpha_f = 1.0  # Weight for fouls committed

    # Calculate unified indiscipline score
    indiscipline = alpha_y * yellow_cards + alpha_r * red_cards + alpha_f * fouls_committed
    logger.info(f"Unified Indiscipline Score = {alpha_y}*{yellow_cards} + {alpha_r}*{red_cards} + {alpha_f}*{fouls_committed} = {indiscipline:.4f}")

    # Normalize using historical maximum or reference value
    max_indiscipline = stats.get("max_indiscipline", max_indiscipline_reference)
    logger.info(f"Using max_indiscipline = {max_indiscipline} for normalization")

    if max_indiscipline > 0:
        normalized_indiscipline = indiscipline / max_indiscipline
    else:
        normalized_indiscipline = 0

    logger.info(f"Normalized Penalty = {indiscipline:.4f} / {max_indiscipline} = {normalized_indiscipline:.4f}")

    return normalized_indiscipline


def calculate_discipline(stats, wbase=1.0, max_indiscipline_reference=10):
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
    logger.info("Calculating discipline score...")

    # Step 1: Calculate raw indiscipline penalty
    indiscipline_penalty = calculate_indiscipline_penalty(stats, max_indiscipline_reference)
    logger.info(f"Raw Indiscipline Penalty = {indiscipline_penalty:.4f}")

    # Step 2: Adjust penalty based on match intensity
    match_intensity = stats.get("match_intensity", 1)
    intensity_adjustment = 1 + (1 - match_intensity)
    adjusted_penalty = indiscipline_penalty * intensity_adjustment
    logger.info(f"Match Intensity Adjustment = 1 + (1 - {match_intensity}) = {intensity_adjustment:.4f}")
    logger.info(f"Adjusted Penalty = {indiscipline_penalty:.4f} * {intensity_adjustment:.4f} = {adjusted_penalty:.4f}")

    # Step 3: Apply base weight
    discipline_penalty = wbase * adjusted_penalty
    logger.info(f"Weighted Penalty = {wbase} * {adjusted_penalty:.4f} = {discipline_penalty:.4f}")

    # Step 4: Calculate final score
    discipline_score = 1 - discipline_penalty
    discipline_score = max(0, min(1, discipline_score))
    logger.info(f"Discipline Score = max(0, min(1, 1 - {discipline_penalty:.4f})) = {discipline_score:.4f}")

    return discipline_score