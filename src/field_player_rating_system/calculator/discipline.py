from field_player_rating_system.config.discipline_internal_weights import DISCIPLINE_WEIGHTS_BY_ROLE
from field_player_rating_system.utils.log_config import setup_logger

logger = setup_logger('discipline', 'discipline.log')

DEFAULT_DISCIPLINE_WEIGHTS = {
    "yellow_card_weight": 3.0,
    "red_card_weight": 6.0,
    "foul_weight": 1.0
}

def calculate_indiscipline_penalty(stats, role, max_indiscipline_reference=10):
    """
    Calculates the indiscipline penalty based on role-dependent weights.
    """
    logger.info(f"Calculating indiscipline penalty for role: {role}")

    weights = DISCIPLINE_WEIGHTS_BY_ROLE.get(role, DEFAULT_DISCIPLINE_WEIGHTS)
    max_indiscipline = weights.get("max_indiscipline_reference", max_indiscipline_reference)

    yellow_cards = stats.get("yellow_cards", 0) or 0
    red_cards = stats.get("red_cards", 0) or 0
    fouls_committed = stats.get("fouls_committed", 0) or 0

    alpha_y = weights["yellow_card_weight"]
    alpha_r = weights["red_card_weight"]
    alpha_f = weights["foul_weight"]

    indiscipline = alpha_y * yellow_cards + alpha_r * red_cards + alpha_f * fouls_committed
    logger.info(f"Weighted Indiscipline Score = {indiscipline:.4f} "
                f"({alpha_y}*{yellow_cards} + {alpha_r}*{red_cards} + {alpha_f}*{fouls_committed})")

    normalized = indiscipline / max_indiscipline if max_indiscipline > 0 else 0
    logger.info(f"Normalized Penalty = {normalized:.4f}")

    return normalized


def calculate_discipline(stats, role, wbase=1.0, max_indiscipline_reference=10):
    """
    Final score adjusted by match intensity.
    """
    logger.info(f"Calculating discipline score for role: {role}")
    indiscipline_penalty = calculate_indiscipline_penalty(stats, role, max_indiscipline_reference)
    match_intensity = stats.get("match_intensity", 1) or 0
    intensity_adjustment = 1 + (1 - match_intensity)
    adjusted_penalty = indiscipline_penalty * intensity_adjustment

    discipline_penalty = wbase * adjusted_penalty
    score = max(0, min(1, 1 - discipline_penalty))

    logger.info(f"Final Discipline Score = {score:.4f}")
    return score
