from field_player_rating_system.config.offensive_internal_weights import OFFENSIVE_WEIGHTS_BY_ROLE, \
    DEFAULT_OFFENSIVE_WEIGHTS
from field_player_rating_system.utils.log_config import setup_logger

logger = setup_logger('offensive_contribution', 'offensive_contribution.log')

def calculate_goals(stats: dict) -> float:
    """
    Evaluates scoring efficiency.

    Metrics used:
    - goals_scored

    Auxiliary metrics used:
    - total_xG
    - normalized_team_offensive_efficiency
    - normalized_team_effective_shot_ratio
    """
    ...


def calculate_assists(stats: dict) -> float:
    """
    Evaluates the number of assists given.

    Metrics used:
    - total_assists

    Auxiliary metrics used:
    - normalized_team_avg_assists
    - team_offensive_efficiency
    """
    ...


def calculate_shooting(stats: dict) -> float:
    """
    Evaluates shot quality and contribution to team attack.

    Metrics used:
    - total_shots_on_target
    - goals_scored

    Auxiliary metrics used:
    - total_xG
    - normalized_team_effective_shot_ratio
    - normalized_avg_shots_conceded (para ajustar según lo que se espera del rival)
    """
    ...


def calculate_offensive_contribution(stats: dict, role: str) -> float:
    """
    Aggregates all offensive metrics into a single score.

    Components:
    - Goals
    - Assists
    - Shooting
    """
    weights = OFFENSIVE_WEIGHTS_BY_ROLE.get(role, DEFAULT_OFFENSIVE_WEIGHTS)

    goal_score = calculate_goals(stats)
    assist_score = calculate_assists(stats)
    shooting_score = calculate_shooting(stats)

    total = (
        weights["goals"] * goal_score +
        weights["assists"] * assist_score +
        weights["shooting"] * shooting_score
    )

    return total

