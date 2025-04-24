from field_player_rating_system.utils.log_config import setup_logger

# Configuración del logger para trazabilidad
logger = setup_logger('discipline', 'discipline.log')


def calculate_indiscipline_penalty(stats, max_indiscipline_reference=10):
    """
    Calculates the indiscipline penalty based on yellow cards, red cards, and fouls committed.

    Metrics used:
    - yellow_cards
    - red_cards
    - fouls_committed

    Auxiliary metrics used:
    - match_intensity
    - normalized_team_difficulty_index
    - total_match_actions (opcional para ponderación contextual)

    Returns:
    - Normalized penalty in [0, 1]
    """
    logger.info("Calculating indiscipline penalty...")

    yellow_cards = stats.get("yellow_cards", 0)
    red_cards = stats.get("red_cards", 0)
    fouls_committed = stats.get("fouls_committed", 0)

    logger.info(f"Inputs - Yellow Cards: {yellow_cards}, Red Cards: {red_cards}, Fouls Committed: {fouls_committed}")

    alpha_y = 3.0  # Peso para amarillas
    alpha_r = 6.0  # Peso para rojas
    alpha_f = 1.0  # Peso para faltas

    indiscipline = alpha_y * yellow_cards + alpha_r * red_cards + alpha_f * fouls_committed
    logger.info(f"Unified Indiscipline Score = {indiscipline:.4f}")

    max_indiscipline = stats.get("max_indiscipline", max_indiscipline_reference)
    if max_indiscipline > 0:
        normalized = indiscipline / max_indiscipline
    else:
        normalized = 0

    logger.info(f"Normalized Penalty = {normalized:.4f}")

    return normalized


def calculate_discipline(stats, wbase=1.0, max_indiscipline_reference=10):
    """
    Calculates the final discipline score for a field player.

    Final Score = 1 - penalty adjusted by match intensity.

    Metrics used:
    - yellow_cards
    - red_cards
    - fouls_committed

    Auxiliary metrics used:
    - match_intensity

    Returns:
    - A score in [0, 1], where higher = better discipline
    """
    logger.info("Calculating discipline score...")

    indiscipline_penalty = calculate_indiscipline_penalty(stats, max_indiscipline_reference)
    match_intensity = stats.get("match_intensity", 1)
    intensity_adjustment = 1 + (1 - match_intensity)
    adjusted_penalty = indiscipline_penalty * intensity_adjustment

    logger.info(f"Adjusted Penalty = {adjusted_penalty:.4f} (intensity factor: {intensity_adjustment:.4f})")

    discipline_penalty = wbase * adjusted_penalty
    score = max(0, min(1, 1 - discipline_penalty))

    logger.info(f"Final Discipline Score = {score:.4f}")

    return score
