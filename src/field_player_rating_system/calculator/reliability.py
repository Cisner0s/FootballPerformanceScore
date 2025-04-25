from field_player_rating_system.utils.log_config import setup_logger
from field_player_rating_system.config.reliability_internal_weights import RELIABILITY_WEIGHTS_BY_ROLE, DEFAULT_RELIABILITY_WEIGHTS

logger = setup_logger('reliability', 'reliability.log')


def calculate_negative_events_penalty(stats, wneg, max_events_reference):
    logger.info("Calculating negative events penalty...")

    errors = stats.get("errors", 0)
    duels_lost = stats.get("defensive_duels_total", 0) - stats.get("defensive_duels_won", 0)
    if duels_lost < 0:
        duels_lost = 0

    negative_score = errors + 0.5 * duels_lost
    max_events = stats.get("max_negative_events", max_events_reference)

    normalized = negative_score / max_events if max_events > 0 else 0
    penalty = wneg * normalized

    logger.info(f"Negative Events Penalty = {penalty:.4f} from normalized score {normalized:.4f}")
    return penalty


def calculate_stability_bonus(stats, wpos, max_recoveries_reference):
    logger.info("Calculating stability bonus...")

    recoveries = stats.get("interceptions", 0)
    max_recoveries = stats.get("max_recoveries", max_recoveries_reference)

    normalized = recoveries / max_recoveries if max_recoveries > 0 else 0
    bonus = wpos * normalized

    logger.info(f"Stability Bonus = {bonus:.4f} from normalized score {normalized:.4f}")
    return bonus


def calculate_reliability(stats, role):
    """
    Combines negative and positive events to compute reliability score.

    Role-dependent parameters are loaded from config.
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
