from field_player_rating_system.calculator.defensive_performance import calculate_defensive_performance
from field_player_rating_system.calculator.offensive_contribution import calculate_offensive_contribution
from field_player_rating_system.calculator.playmaking import calculate_playmaking
from field_player_rating_system.calculator.dribbling_and_carrying import calculate_dribbling_and_carrying
from field_player_rating_system.calculator.discipline import calculate_discipline
from field_player_rating_system.calculator.reliability import calculate_reliability

from field_player_rating_system.utils.log_config import setup_logger
from field_player_rating_system.config.weights_config import ROLE_WEIGHTS

logger = setup_logger('final_score', 'final_score_field_players.log')


def calculate_field_player_score(stats, role: str):
    """
    Calculates the final performance score for a field player, using role-specific
    module weights and internal role-aware submetric weights.

    Parameters:
    - stats: dict with all raw and auxiliary stats of the player.
    - role: string identifier of the player's tactical role.

    Returns:
    - final_score: float in [0, 1]
    - scores: dict with individual module scores
    """
    logger.info(f"Starting field player score calculation for role: {role}")

    if role not in ROLE_WEIGHTS:
        logger.error(f"Unknown role: {role}")
        return None, None

    weights = ROLE_WEIGHTS[role]

    def safe(metric_name, func):
        try:
            score = func(stats, role) if "role" in func.__code__.co_varnames else func(stats)
            logger.info(f"{metric_name} = {score:.4f}")
            return score
        except Exception as e:
            logger.error(f"Error in {metric_name}: {e}")
            return 0.0

    scores = {
        "defensive": safe("defensive", calculate_defensive_performance),
        "offensive": safe("offensive", calculate_offensive_contribution),
        "playmaking": safe("playmaking", calculate_playmaking),
        "dribbling": safe("dribbling", calculate_dribbling_and_carrying),
        "reliability": safe("reliability", calculate_reliability),
        "discipline": safe("discipline", calculate_discipline),
    }

    final_score = (
        weights["defensive"] * scores["defensive"] +
        weights["offensive"] * scores["offensive"] +
        weights["playmaking"] * scores["playmaking"] +
        weights["dribbling"] * scores["dribbling"] +
        weights["reliability"] * scores["reliability"] +
        weights["discipline"] * (1 - scores["discipline"])  # Penalización
    )

    logger.info(f"✅ Final Raw Score for role {role}: {final_score:.4f}")
    return final_score, scores
