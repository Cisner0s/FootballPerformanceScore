from field_player_rating_system.utils.log_config import setup_logger

logger = setup_logger('reliability', 'reliability.log')


def calculate_negative_events_penalty(stats, wneg=0.7, max_events_reference=4):
    """
    Calculates the penalty for unforced or critical mistakes.

    Metrics used:
    - errors (errores no forzados o entregas peligrosas)
    - unsuccessful_passes (solo si disponibles como proxy)
    - defensive_duels_lost (opcional si se modela como errores en defensa)

    Auxiliary metrics used:
    - normalized_defensive_dependency
    - normalized_team_difficulty_index
    - total_match_actions

    Returns:
    - Penalty score in [0, wneg]
    """
    logger.info("Calculating negative events penalty...")

    errors = stats.get("errors", 0)
    duels_lost = stats.get("defensive_duels_total", 0) - stats.get("defensive_duels_won", 0)
    if duels_lost < 0: duels_lost = 0  # fallback

    negative_score = errors + 0.5 * duels_lost
    max_events = stats.get("max_negative_events", max_events_reference)

    if max_events > 0:
        normalized = negative_score / max_events
    else:
        normalized = 0

    penalty = wneg * normalized
    logger.info(f"Negative Events Penalty = {penalty:.4f} from normalized score {normalized:.4f}")
    return penalty


def calculate_stability_bonus(stats, wpos=0.3, max_recoveries_reference=15):
    """
    Calculates a bonus for clean and consistent defensive actions.

    Metrics used:
    - recoveries (si se modela)
    - interceptions (como proxy si recoveries no existen)

    Auxiliary metrics used:
    - normalized_team_defensive_activity
    - defensive_dependency

    Returns:
    - Bonus score in [0, wpos]
    """
    logger.info("Calculating stability bonus...")

    recoveries = stats.get("interceptions", 0)  # usamos intercepciones como proxy
    max_recoveries = stats.get("max_recoveries", max_recoveries_reference)

    if max_recoveries > 0:
        normalized = recoveries / max_recoveries
    else:
        normalized = 0

    bonus = wpos * normalized
    logger.info(f"Stability Bonus = {bonus:.4f} from normalized score {normalized:.4f}")
    return bonus


def calculate_reliability(stats, wneg=0.7, wpos=0.3, max_events_reference=4, max_recoveries_reference=15):
    """
    Combines negative and positive events to compute reliability.

    Returns:
    - Reliability score in [0, 1], where higher means more reliable.
    """
    logger.info("Calculating final reliability score...")

    penalty = calculate_negative_events_penalty(stats, wneg, max_events_reference)
    bonus = calculate_stability_bonus(stats, wpos, max_recoveries_reference)

    score = max(0, min(1, 1 - penalty + bonus))
    logger.info(f"Final Reliability Score = {score:.4f}")

    return score
