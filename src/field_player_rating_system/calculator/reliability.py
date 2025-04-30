from math import log1p
from field_player_rating_system.utils.log_config import setup_logger
from field_player_rating_system.config.reliability_internal_weights import RELIABILITY_WEIGHTS_BY_ROLE, DEFAULT_RELIABILITY_WEIGHTS

logger = setup_logger('reliability', 'reliability.log')


def calculate_negative_events_penalty(stats, wneg, max_events_reference):
    logger.info("Calculating negative events penalty...")

    errors = stats.get("errors", 0)
    duels_total = stats.get("defensive_duels_total", 0)
    duels_won = stats.get("defensive_duels_won", 0)
    duels_lost = max(0, duels_total - duels_won)

    # Losing duels is more important than making specific mistakes (better distribution)
    negative_score = 2.0 * errors + 1.5 * duels_lost
    max_events = stats.get("max_negative_events", max_events_reference)

    # Logarithmic penalty for greater sensitivity at low values
    normalized = log1p(negative_score) / log1p(max_events) if max_events > 0 else 0
    penalty = wneg * normalized

    logger.info(f"Errors: {errors}, Duels Lost: {duels_lost}, Normalized: {normalized:.4f}, Penalty: {penalty:.4f}")
    return penalty


def calculate_stability_bonus(stats, wpos, max_recoveries_reference):
    logger.info("Calculating stability bonus...")

    recoveries = stats.get("interceptions", 0)
    max_recoveries = stats.get("max_recoveries", max_recoveries_reference)

    # Proportional bonus, not easily saturated
    normalized = log1p(recoveries) / log1p(max_recoveries) if max_recoveries > 0 else 0
    bonus = wpos * normalized

    logger.info(f"Interceptions: {recoveries}, Normalized: {normalized:.4f}, Bonus: {bonus:.4f}")
    return bonus


def calculate_reliability(stats, role):
    """
    Reliability score combining negative event penalty and recovery bonus.

    The formula:
    score = clamp(1 - penalty + bonus, 0, 1)
    Penalizes more strongly, bonuses more gradually.
    """
    logger.info(f"Calculating reliability score for role: {role}")
    weights = RELIABILITY_WEIGHTS_BY_ROLE.get(role, DEFAULT_RELIABILITY_WEIGHTS)

    wneg = weights["wneg"]
    wpos = weights["wpos"]
    max_events_reference = weights["max_events_reference"]
    max_recoveries_reference = weights["max_recoveries_reference"]

    penalty = calculate_negative_events_penalty(stats, wneg, max_events_reference)
    bonus = calculate_stability_bonus(stats, wpos, max_recoveries_reference)

    score = max(0, min(1, 1 - penalty + bonus))
    logger.info(f"Final Reliability Score = {score:.4f}")
    return score
