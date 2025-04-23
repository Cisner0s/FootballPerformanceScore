import math

from gk_rating_system.utils.log_config import setup_logger

# Configure logger for this module
logger = setup_logger('reliability', 'reliability.log')


def calculate_negative_events_penalty(stats, wneg=0.75, max_events_reference=3):
    """
    Calculate the penalty for negative events (errors, own goals, and penalties conceded).

    Parameters:
    - stats: A dictionary containing the following keys:
        - errors: Number of critical errors made by the goalkeeper.
        - own_goals: Number of own goals scored by the goalkeeper.
        - penalty_kicks_conceded: Number of penalties conceded by the goalkeeper.
        - max_negative_events: Historical maximum value of EventosNegativos for normalization.
                              If not available, a reference value will be used.
    - wneg: Weight for negative events penalty (default is 0.75).
    - max_events_reference: Reference value for normalization if historical maximum is unavailable (default is 4).

    Returns:
    - The normalized and weighted penalty for negative events.
    """
    logger.info("Calculating negative events penalty...")
    errors = stats.get("errors", 0)
    penalties = stats.get("penalty_kicks_conceded", 0)
    own_goals = stats.get("own_goals", 0)

    logger.info(f"Inputs - Errors: {errors}, Penalties Conceded: {penalties}, Own Goals: {own_goals}")

    # Calculate unified negative events score
    negative_events = errors + 2 * penalties + 2.5 * own_goals
    logger.info(f"Unified Negative Events Score = {errors} + 2*{penalties} + 2.5*{own_goals} = {negative_events:.4f}")

    # Determine normalization factor
    max_negative_events = stats.get("max_negative_events", max_events_reference)
    logger.info(f"Using max_negative_events = {max_negative_events} for normalization")

    if max_negative_events > 0:
        normalized_negative_events = negative_events / max_negative_events
        logger.info(
            f"Normalized Negative Events = {negative_events:.4f} / {max_negative_events} = {normalized_negative_events:.4f}")
    else:
        normalized_negative_events = 0
        logger.info("max_negative_events is zero or invalid. Normalized value set to 0.")

    # Apply weight
    penalty = wneg * normalized_negative_events
    logger.info(f"Penalty = {wneg} * {normalized_negative_events:.4f} = {penalty:.4f}")

    return penalty


def calculate_positive_clearance_bonus(stats, wpos=0.25, max_clearances_reference=15):
    """
    Calculate the bonus for positive clearances made by the goalkeeper.

    Parameters:
    - stats: A dictionary containing the following keys:
        - clearances: Number of clearances made by the goalkeeper.
        - max_clearances: Historical maximum value of clearances for normalization.
                         If not available, a reference value will be used.
    - wpos: Weight for positive clearance bonus (default is 0.25).
    - max_clearances_reference: Reference value for normalization if historical maximum is unavailable (default is 15).

    Returns:
    - The normalized and weighted bonus for positive clearances.
    """
    logger.info("Calculating positive clearance bonus...")

    clearances = stats.get("clearances", 0)
    max_clearances = stats.get("max_clearances", max_clearances_reference)

    logger.info(f"Inputs - Clearances: {clearances}, Max Clearances: {max_clearances}")

    if max_clearances > 0:
        normalized_clearances = math.log(1 + clearances) / math.log(1 + max_clearances)
        logger.info(
            f"Normalized Clearances = log(1 + {clearances}) / log(1 + {max_clearances}) = {normalized_clearances:.4f}")
    else:
        normalized_clearances = 0
        logger.info("max_clearances is zero or invalid. Normalized clearances set to 0.")

    bonus = wpos * normalized_clearances
    logger.info(f"Bonus = {wpos} * {normalized_clearances:.4f} = {bonus:.4f}")

    return bonus



def calculate_reliability(stats, wneg=0.75, wpos=0.25, max_events_reference=3, max_clearances_reference=15):
    """
    Calculate the overall reliability score for a goalkeeper, considering both negative events and positive clearances.

    Parameters:
    - stats: A dictionary containing the following keys:
        - errors: Number of critical errors made by the goalkeeper.
        - own_goals: Number of own goals scored by the goalkeeper.
        - penalti_kicks_conceded: Number of penalties conceded by the goalkeeper.
        - clearances: Number of clearances made by the goalkeeper.
        - max_negative_events: Historical maximum value of EventosNegativos for normalization.
                              If not available, a reference value will be used.
        - max_clearances: Historical maximum value of clearances for normalization.
                         If not available, a reference value will be used.
    - wneg: Weight for negative events penalty (default is 0.75).
    - wpos: Weight for positive clearance bonus (default is 0.25).
    - max_events_reference: Reference value for normalization if historical maximum for negative events is unavailable (default is 4).
    - max_clearances_reference: Reference value for normalization if historical maximum for clearances is unavailable (default is 15).

    Returns:
    - The final reliability score (higher values indicate better reliability).
    """
    logger.info("Calculating overall reliability score...")

    # Calculate the penalty for negative events
    negative_penalty = calculate_negative_events_penalty(stats, wneg, max_events_reference)
    logger.info(f"Negative Events Penalty = {negative_penalty:.4f}")

    # Calculate the bonus for positive clearances
    positive_bonus = calculate_positive_clearance_bonus(stats, wpos, max_clearances_reference)
    logger.info(f"Positive Clearances Bonus = {positive_bonus:.4f}")

    # Final reliability formula
    reliability_score = min(1.0, max(0, 1 - negative_penalty + positive_bonus))
    logger.info(
        f"Reliability Score = max(0, 1 - {negative_penalty:.4f} + {positive_bonus:.4f}) = {reliability_score:.4f}")

    return reliability_score