import math

from gk_rating_system.utils.log_config import setup_logger

# Configure logger for this module
logger = setup_logger('reliability', 'reliability.log')


def calculate_negative_events_penalty(stats, wneg=0.35, max_events_reference=3):
    """
    Calculate the penalty for negative events (errors, own goals, and penalties conceded).

    Parameters:
    - stats: A dictionary containing the following keys:
        - errors: Number of critical errors made by the goalkeeper.
        - own_goals: Number of own goals scored by the goalkeeper.
        - penalti_kicks_conceded: Number of penalties conceded by the goalkeeper.
        - max_negative_events: Historical maximum value of EventosNegativos for normalization.
                              If not available, a reference value will be used.
    - wneg: Weight for negative events penalty (default is 0.35).
    - max_events_reference: Reference value for normalization if historical maximum is unavailable (default is 3).

    Returns:
    - The normalized and weighted penalty for negative events.
    """
    # Calculate unified negative events score
    negative_events = (
            stats["errors"] +
            1.5 * stats["penalti_kicks_conceded"] +
            2 * stats["own_goals"]
    )

    # Normalize using historical maximum or reference value
    max_negative_events = stats.get("max_negative_events", max_events_reference)
    if max_negative_events > 0:
        normalized_negative_events = negative_events / max_negative_events
    else:
        normalized_negative_events = 0

    # Apply weight to calculate the penalty
    penalty = wneg * normalized_negative_events

    return penalty


def calculate_positive_clearance_bonus(stats, wpos=0.25, max_clearances_reference=10):
    """
    Calculate the bonus for positive clearances made by the goalkeeper.

    Parameters:
    - stats: A dictionary containing the following keys:
        - clearances: Number of clearances made by the goalkeeper.
        - max_clearances: Historical maximum value of clearances for normalization.
                         If not available, a reference value will be used.
    - wpos: Weight for positive clearance bonus (default is 0.25).
    - max_clearances_reference: Reference value for normalization if historical maximum is unavailable (default is 10).

    Returns:
    - The normalized and weighted bonus for positive clearances.
    """
    # Normalize clearances using logarithmic scaling
    clearances = stats["clearances"]
    max_clearances = stats.get("max_clearances", max_clearances_reference)

    if max_clearances > 0:
        normalized_clearances = math.log(1 + clearances) / math.log(1 + max_clearances)
    else:
        normalized_clearances = 0

    # Apply weight to calculate the bonus
    bonus = wpos * normalized_clearances

    return bonus



def calculate_reliability(stats, wneg=0.35, wpos=0.25, max_events_reference=3, max_clearances_reference=10):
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
    - wneg: Weight for negative events penalty (default is 0.35).
    - wpos: Weight for positive clearance bonus (default is 0.25).
    - max_events_reference: Reference value for normalization if historical maximum for negative events is unavailable (default is 3).
    - max_clearances_reference: Reference value for normalization if historical maximum for clearances is unavailable (default is 10).

    Returns:
    - The final reliability score (higher values indicate better reliability).
    """
    # Calculate the penalty for negative events
    negative_penalty = calculate_negative_events_penalty(stats, wneg, max_events_reference)

    # Calculate the bonus for positive clearances
    positive_bonus = calculate_positive_clearance_bonus(stats, wpos, max_clearances_reference)

    # Final reliability formula
    reliability_score = max(0, 1 - negative_penalty + positive_bonus)

    # Ensure the score stays within [0, 1] if desired (optional rescaling)
    # reliability_score = min(1, reliability_score)

    return reliability_score