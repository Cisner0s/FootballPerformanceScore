from math import log1p

from field_player_rating_system.config.offensive_internal_weights import OFFENSIVE_WEIGHTS_BY_ROLE, \
    DEFAULT_OFFENSIVE_WEIGHTS
from field_player_rating_system.utils.log_config import setup_logger

logger = setup_logger('offensive_contribution', 'offensive_contribution.log')

def calculate_goals(stats: dict) -> float:
    """
    Evaluates scoring efficiency.

    Metrics used:
    - goals               → from stats
    - xG                  → from stats_summary

    Auxiliary metrics used:
    - normalized_team_offensive_efficiency → from player_metrics.metric_name = 'normalized_team_offensive_efficiency'
    """
    logger.info("Calculating offensive goals score...")

    goals = stats.get("goals", 0)
    xG = stats.get("xG", 0.1)
    team_efficiency = stats.get("normalized_team_offensive_efficiency", 0.5)

    xG = max(xG, 0.1)  # avoid division by zero
    efficiency_ratio = goals / xG
    adjusted_efficiency = efficiency_ratio * team_efficiency

    score = min(adjusted_efficiency / 1.5, 1.5)

    # Fallback: if there's presence (goals or xG > 0.2), assign minimum base
    if (goals > 0 or xG >= 0.2):
        score = max(score, 0.3)

    logger.info(f"Goals: {goals}, xG: {xG:.4f}, Team Eff.: {team_efficiency:.4f} → Score: {score:.4f}")
    return score



def calculate_assists(stats: dict) -> float:
    """
    Evaluates the quality and volume of assists and expected assists (xAG).

    Metrics used:
    - assists               → from stats
    - xAG                   → from stats_summary

    Auxiliary metrics used:
    - normalized_team_avg_assists
    - normalized_team_offensive_efficiency
    """
    logger.info("Calculating offensive assists score...")

    assists = stats.get("assists", 0)
    xAG = stats.get("expected_assists", 0.0)
    team_avg_assists = stats.get("normalized_team_avg_assists", 0.5)
    team_efficiency = stats.get("normalized_team_offensive_efficiency", 0.5)

    # Base: actual assists and expected assists
    creation_value = assists + 0.75 * xAG
    context = (0.5 + 0.5 * team_avg_assists) * team_efficiency

    raw_score = creation_value * context
    score = min(raw_score / 1.5, 1.5)

    # Fallback base if there is creation
    if assists > 0 or xAG >= 0.2:
        score = max(score, 0.3)

    logger.info(f"Assists: {assists}, xAG: {xAG:.4f}, Team Avg Assists: {team_avg_assists:.4f}, "
                f"Eff.: {team_efficiency:.4f} → Score: {score:.4f}")
    return score


def calculate_shooting(stats: dict) -> float:
    """
    Evaluates shot precision, conversion and expected conversion.

    Metrics used:
    - shots                   → from stats_summary.shots
    - shots_on_target         → from stats_summary.shots_on_target
    - goals                   → from stats.goals
    - xG                      → from stats_summary.xG

    Auxiliary metrics used:
    - normalized_team_effective_shot_ratio → from player_metrics
    - normalized_avg_shots_conceded       → from player_metrics
    """
    logger.info("Calculating offensive shooting score...")

    shots = stats.get("shots", 0)
    shots_on_target = stats.get("shots_on_target", 0)
    goals = stats.get("goals", 0)
    xG = stats.get("xG", 0)

    team_shot_ratio = stats.get("normalized_team_effective_shot_ratio", 0.5)
    avg_shots_conceded = stats.get("normalized_avg_shots_conceded", 0.5)

    # Total fallback if there is no useful data
    if shots == 0 and goals == 0 and xG == 0:
        logger.warning("No shooting data available, returning fallback score = 0.25")
        return 0.25

    # Minimum values to avoid divisions by 0 or explosions
    shots = max(shots, 1)
    xG = max(xG, 0.1)

    # Basic metrics
    precision = shots_on_target / shots
    conversion = goals / shots
    expected_conversion = goals / xG

    # Contextualization
    context = (team_shot_ratio + (1 - avg_shots_conceded)) / 2
    context = min(max(context, 0.5), 1.5)

    # Penalty if there are too few shots (deceptive efficiencies)
    low_sample = shots < 2
    adjustment = 0.85 if low_sample else 1.0

    # Total score with conservative weights
    raw_score = (
        0.45 * precision +
        0.4 * conversion +
        0.15 * expected_conversion
    ) * context * adjustment

    score = min(max(raw_score / 1.0, 0), 1.0)

    logger.info(f"Shots: {shots}, On Target: {shots_on_target}, Goals: {goals}, xG: {xG:.2f}")
    logger.info(f"Precision: {precision:.2f}, Conv.: {conversion:.2f}, xG Ratio: {expected_conversion:.2f}, "
                f"Context: {context:.2f}, Low Sample: {low_sample} → Score: {score:.4f}")

    return score

def calculate_chance_creation(stats: dict) -> float:
    """
    Evaluates a player's contribution to creating chances,
    including both shots and goals created via different types of actions.

    Metrics used:
    - shot_creating_actions → from stats_summary.shot_creating_actions
    - goal_creating_actions → from stats_summary.goal_creating_actions

    Auxiliary metrics used:
    - normalized_team_offensive_efficiency → from player_metrics
    """
    logger.info("Calculating chance creation score...")

    sca = stats.get("shot_creating_actions", 0)
    gca = stats.get("goal_creating_actions", 0)
    team_efficiency = stats.get("normalized_team_offensive_efficiency", 0.5)

    raw = (0.6 * sca + 1.2 * gca) * team_efficiency
    score = min(raw / 1.0, 1.5)

    if sca > 0 or gca > 0:
        score = max(score, 0.3)

    logger.info(f"SCA: {sca}, GCA: {gca}, Team Eff.: {team_efficiency:.2f} → Score: {score:.4f}")
    return score


def calculate_offensive_contribution(stats: dict, role: str) -> float:
    """
    Aggregates all offensive metrics into a single score.

    Components:
    - Goals
    - Assists
    - Shooting
    - Chance Creation
    """
    weights = OFFENSIVE_WEIGHTS_BY_ROLE.get(role, DEFAULT_OFFENSIVE_WEIGHTS)

    goal_score = calculate_goals(stats)
    assist_score = calculate_assists(stats)
    shooting_score = calculate_shooting(stats)
    chance_creation_score = calculate_chance_creation(stats)

    total = (
        weights["goals"] * goal_score +
        weights["assists"] * assist_score +
        weights["shooting"] * shooting_score +
        weights["chance_creation"] * chance_creation_score
    )

    return min(max(total, 0), 1.0)

