from field_player_rating_system.config.playmaking_internal_weights import PLAYMAKING_WEIGHTS_BY_ROLE, \
    DEFAULT_PLAYMAKING_WEIGHTS
from field_player_rating_system.utils.log_config import setup_logger

logger = setup_logger('playmaking', 'playmaking.log')

def calculate_pass_volume(stats: dict) -> float:
    """
    Evaluates total passing volume and activity.

    Metrics used:
    - total_progressive_passes

    Auxiliary metrics used:
    - normalized_team_avg_progressive_passes
    - normalized_possession_efficiency
    - normalized_team_offensive_efficiency
    """
    ...


def calculate_progression(stats: dict) -> float:
    """
    Evaluates ability to advance the play through progressive passing.

    Metrics used:
    - total_progressive_passes

    Auxiliary metrics used:
    - normalized_combined_dependency
    - normalized_team_avg_progressive_passes
    - normalized_offensive_dependency
    """
    ...


def calculate_pass_quality(stats: dict) -> float:
    """
    Evaluates the contextual impact of a player's passes.

    Metrics used:
    - total_progressive_passes
    - total_assists

    Auxiliary metrics used:
    - normalized_team_avg_assists
    - team_avg_progressive_passes
    - normalized_team_offensive_efficiency
    """
    ...


def calculate_playmaking(stats: dict, role: str) -> float:
    """
    Combines submetrics related to passing, progression, and creativity.

    Components:
    - Pass Volume
    - Progression
    - Pass Quality
    """
    weights = PLAYMAKING_WEIGHTS_BY_ROLE.get(role, DEFAULT_PLAYMAKING_WEIGHTS)

    volume_score = calculate_pass_volume(stats)
    progression_score = calculate_progression(stats)
    quality_score = calculate_pass_quality(stats)

    total = (
        weights["pass_volume"] * volume_score +
        weights["progression"] * progression_score +
        weights["pass_quality"] * quality_score
    )

    return total
