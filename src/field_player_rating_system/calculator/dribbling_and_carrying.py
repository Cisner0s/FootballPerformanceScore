from math import log1p

from field_player_rating_system.config.dribbling_internal_weights import DRIBBLING_WEIGHTS_BY_ROLE, \
    DEFAULT_DRIBBLING_WEIGHTS
from field_player_rating_system.utils.log_config import setup_logger

logger = setup_logger('dribbling_and_carrying', 'dribbling_and_carrying.log')

def calculate_dribbling_success(stats: dict) -> float:
    """
    Measures how often the player succeeds in dribbling attempts.

    Uses:
    - take_ons_attempted
    - take_ons_successful
    - take_ons_successful_pct
    - take_ons_tackled
    - take_ons_tackled_pct

    Returns:
    A float between 0 and 1.
    """
    logger.info("Calculating dribbling success...")

    attempted = stats.get("take_ons_attempted") or 0
    successful = stats.get("take_ons_successful") or 0
    tackled = stats.get("take_ons_tackled") or 0

    # Fallback if no attempts were made
    if attempted == 0:
        logger.warning("No dribbling attempts registered, assigning fallback score = 0.25")
        return 0.25

    # Score based on actual ratio
    success_ratio = successful / attempted
    tackled_ratio = tackled / attempted

    # Normalize: 0.5 = average dribbler, 1.0 = elite (>75% success), 0.0 = <25% success
    score = (success_ratio - 0.20) / 0.45  # 0.20–0.65 range → 0–1
    score = max(min(score, 1.0), 0.0)

    # Apply penalty if tackled too much
    if tackled_ratio > 0.5:
        score *= 0.85

    logger.info(f"Dribbles: {attempted}, Success: {successful}, Tackled: {tackled}, "
                f"→ Ratio: {success_ratio:.2f}, Final Score: {score:.4f}")
    return score


def calculate_carrying_quality(stats: dict) -> float:
    """
    Evaluates the player's volume and effectiveness in carrying the ball.

    Uses:
    - carries
    - carries_progressive_distance
    - progressive_carries
    - carries_into_final_third
    - carries_into_penalty_area

    Returns:
    A float between 0 and 1.
    """
    logger.info("Calculating carrying quality...")

    carries = stats.get("carries") or 0
    progressive_distance = stats.get("carries_progressive_distance") or 0
    progressive_carries = stats.get("progressive_carries") or 0
    into_final_third = stats.get("carries_into_final_third") or 0
    into_penalty_area = stats.get("carries_into_penalty_area") or 0

    # Normalize volume (log scale to soften long tail)
    volume_score = min(log1p(carries) / log1p(35), 1.0)  # 50+ carries = elite volume
    distance_score = min(log1p(progressive_distance) / log1p(1000), 1.0)  # 1500m = elite distance
    progression_score = min(progressive_carries / 4.5, 1.0)  # 8+ progressive = elite

    # Reward dangerous zone penetration
    danger_score = min((into_final_third + 2 * into_penalty_area) / 6, 1.0)  # scaled to 6–8 dangerous carries

    # Composite score
    score = (
        0.25 * volume_score +
        0.25 * distance_score +
        0.25 * progression_score +
        0.25 * danger_score
    )

    logger.info(f"Carries: {carries}, Dist: {progressive_distance}, Prog: {progressive_carries}, "
                f"Final 3rd: {into_final_third}, Box: {into_penalty_area} → Score: {score:.4f}")

    return score

def calculate_possession_risk(stats: dict) -> float:
    """
    Evaluates the risk taken during possession by analyzing losses.

    Uses:
    - miscontrols
    - dispossessed

    Returns:
    A float between 0 and 1.
    """
    logger.info("Calculating possession risk...")

    miscontrols = stats.get("miscontrols") or 0
    dispossessed = stats.get("dispossessed") or 0

    total_losses = miscontrols + dispossessed

    # Normalize over a reasonable range: 0 losses = 0.0, 10+ = max risk
    risk = min(total_losses / 12, 1.0)

    logger.info(f"Miscontrols: {miscontrols}, Dispossessed: {dispossessed} → Risk Score: {risk:.4f}")

    return risk


def calculate_dribbling_impact(stats: dict) -> float:
    """
    Evaluates contextual impact of dribbling and carrying in attack.

    Uses:
    - take_ons_successful
    - progressive_carries
    - carries_into_final_third
    - passes_received
    - progressive_passes_received

    Auxiliary:
    - offensive_dependency
    - normalized_team_offensive_efficiency

    Returns:
    A float between 0 and 1.
    """
    logger.info("Calculating dribbling impact...")

    take_ons_successful = stats.get("take_ons_successful") or 0
    progressive_carries = stats.get("progressive_carries") or 0
    final_third_carries = stats.get("carries_into_final_third") or 0
    passes_received = stats.get("passes_received") or 0
    progressive_received = stats.get("progressive_passes_received") or 0

    # Raw impact from actions
    raw_score = (
        0.25 * min(take_ons_successful / 5, 1.0) +
        0.25 * min(progressive_carries / 5, 1.0) +
        0.25 * min(final_third_carries / 3, 1.0) +
        0.15 * min(progressive_received / 4, 1.0) +
        0.10 * min(passes_received / 20, 1.0)
    )

    team_eff = stats.get("normalized_team_offensive_efficiency")
    dependency = stats.get("offensive_dependency")

    # Default fallback if missing
    team_eff = 0.5 if team_eff is None else team_eff
    dependency = 0.5 if dependency is None else dependency

    context_boost = 1 + (dependency - 0.5) * 0.3 + (1 - team_eff) * 0.2
    adjusted_score = raw_score * context_boost

    final_score = min(max(adjusted_score, 0), 1.0)

    logger.info(f"Take-ons: {take_ons_successful}, Prog Carries: {progressive_carries}, "
                f"Final3rd: {final_third_carries}, ProgRecv: {progressive_received}, Recv: {passes_received}, "
                f"Dep.: {dependency:.2f}, TeamEff.: {team_eff:.2f} → Final Score: {final_score:.4f}")

    return final_score

def calculate_dribbling_and_carrying(stats: dict, role: str) -> float:
    """
    Aggregates metrics related to dribbling and carrying actions.

    Components:
    - Dribbling Success
    - Carrying Quality
    - Possession Risk
    - Dribbling Impact
    """
    weights = DRIBBLING_WEIGHTS_BY_ROLE.get(role, DEFAULT_DRIBBLING_WEIGHTS)

    success_score = calculate_dribbling_success(stats)
    carrying_score = calculate_carrying_quality(stats)
    risk_penalty = calculate_possession_risk(stats)
    impact_score = calculate_dribbling_impact(stats)

    total = (
        weights["dribbling_success"] * success_score +
        weights["carrying_quality"] * carrying_score +
        weights["dribbling_impact"] * impact_score
    ) * (1 - weights.get("possession_risk", 0.1) * risk_penalty)

    return min(max(total, 0), 1.0)
