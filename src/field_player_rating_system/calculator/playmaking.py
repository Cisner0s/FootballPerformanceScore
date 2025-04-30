from math import log1p

from field_player_rating_system.config.playmaking_internal_weights import PLAYMAKING_WEIGHTS_BY_ROLE, DEFAULT_PLAYMAKING_WEIGHTS

from field_player_rating_system.utils.log_config import setup_logger

logger = setup_logger('playmaking', 'playmaking.log')

def calculate_precision_score(stats: dict) -> float:
    """
    Measures the general passing precision adjusted by failed and blocked passes.

    Uses:
    - pass_completion_pct
    - passes_completed
    - passes_attempted
    - passes_blocked

    Auxiliary:
    - normalized_avg_possession
    - match_pressure

    Returns:
    A float between 0 and 1.
    """
    logger.info("Calculating precision score...")

    # Get base completion percentage (default to 0 if None)
    completion_pct = stats.get("pass_completion_pct") or 0

    # Normalize: 0 if <65%, 1 if >=85%
    precision_score = max((completion_pct - 65) / 20, 0)

    # Failure penalty based on missed and blocked passes
    attempted = stats.get("passes_attempted") or 0
    attempted = max(attempted, 1)

    completed = stats.get("passes_completed") or 0
    blocked = stats.get("passes_blocked") or 0

    fail_penalty = max((attempted - completed + 0.5 * blocked) / attempted, 0)

    precision_score *= (1 - min(fail_penalty, 0.5))  # max 50% penalty

    # Context: more possession = higher pressure to be accurate
    possession = stats.get("normalized_avg_possession", 0.5)
    possession_adjustment = 1 - 0.2 * (possession - 0.5)

    # Context: more pressure = harder to be accurate
    pressure = stats.get("match_pressure", 0.5)
    pressure_adjustment = 1 + 0.2 * (pressure - 0.5)

    # Apply both context adjustments
    adjusted_score = precision_score * possession_adjustment * pressure_adjustment
    final_score = min(max(adjusted_score, 0), 1.0)

    logger.info(f"Precision = {precision_score:.4f}, Fail Penalty = {fail_penalty:.2f}, "
                f"Possession = {possession:.2f}, Pressure = {pressure:.2f} → Final = {final_score:.4f}")

    return final_score



def calculate_progression_score(stats: dict) -> float:
    """
    Measures the player's ability to progress the ball forward through volume and impact.

    Uses:
    - progressive_passes
    - passes_progressive_distance
    - passes_into_final_third

    Auxiliary:
    - normalized_team_avg_progressive_passes
    - normalized_team_offensive_efficiency

    Returns:
    A float between 0 and 1.
    """
    logger.info("Calculating progression score...")

    # Direct metrics
    progressive_passes = stats.get("progressive_passes") or 0
    progressive_distance = stats.get("passes_progressive_distance") or 0
    into_final_third = stats.get("passes_into_final_third") or 0

    # Normalize contributions
    volume_score = min(progressive_passes / 10, 1.0)               # good if >=10
    distance_score = min(log1p(progressive_distance) / 8, 1.0)     # 8 ≈ log1p(3000m)
    danger_zone_score = min(into_final_third / 6, 1.0)             # 6+ passes into final third

    base_score = 0.4 * volume_score + 0.3 * distance_score + 0.3 * danger_zone_score

    # Auxiliary context
    team_progressive_avg = stats.get("normalized_team_avg_progressive_passes", 0.5)
    team_efficiency = stats.get("normalized_team_offensive_efficiency", 0.5)

    # Context boosts progression in weak teams and high performing ones
    context_boost = 1 + (1 - team_progressive_avg) * 0.2 + team_efficiency * 0.2
    adjusted_score = base_score * context_boost

    final_score = min(max(adjusted_score, 0), 1.0)

    logger.info(f"Volume: {volume_score:.2f}, Distance: {distance_score:.2f}, Danger: {danger_zone_score:.2f}, "
                f"Context Boost: {context_boost:.2f} → Final Score: {final_score:.4f}")

    return final_score



def calculate_construction_score(stats: dict) -> float:
    """
    Measures the quality and volume of passing to build play.

    Uses:
    - passes_completed
    - passes_completed_medium
    - passes_completed_long
    - pass_completion_pct_medium
    - pass_completion_pct_long

    Auxiliary:
    - normalized_avg_possession
    - match_pressure

    Returns:
    A float between 0 and 1.
    """
    logger.info("Calculating construction score...")

    # Base volume
    completed_medium = stats.get("passes_completed_medium") or 0
    completed_long = stats.get("passes_completed_long") or 0

    total_completed = stats.get("passes_completed", 0)

    # Volume base score (boost long passes 1.5x, normalize to typical 25)
    raw_volume = completed_medium + 1.5 * completed_long
    volume_score = min(log1p(raw_volume) / log1p(25), 1.0)

    # Quality via precision
    pct_medium = stats.get("pass_completion_pct_medium") or 0
    pct_long = stats.get("pass_completion_pct_long") or 0
    quality_score = 0.6 * (pct_medium / 100) + 0.4 * (pct_long / 100)

    base_score = volume_score * quality_score

    # Contextual penalty for easy matches (low pressure, high possession)
    possession = stats.get("normalized_avg_possession", 0.5)
    pressure = stats.get("match_pressure", 0.5)

    # More possession = less impressive to build
    # Less pressure = less impressive to succeed
    context_factor = (1 - (possession - 0.5) * 0.2) * (1 + (pressure - 0.5) * 0.2)
    adjusted_score = base_score * context_factor

    final_score = min(max(adjusted_score, 0), 1.0)

    logger.info(f"Volume: {volume_score:.2f}, Quality: {quality_score:.2f}, "
                f"Context: {context_factor:.2f} → Final Score: {final_score:.4f}")

    return final_score


def calculate_creativity_score(stats: dict) -> float:
    """
    Measures the player's offensive creativity in generating scoring chances.

    Uses:
    - key_passes
    - expected_assists

    Auxiliary:
    - normalized_team_offensive_efficiency

    Returns:
    A float between 0 and 1.
    """
    logger.info("Calculating creativity score...")

    # Direct creation metrics
    key_passes = stats.get("key_passes") or 0
    xAG = stats.get("expected_assists") or 0

    # Normalize key passes and xAG to elite benchmarks
    key_pass_score = min(key_passes / 4, 1.0)         # 4 or more = top performance
    xAG_score = min(xAG / 0.7, 1.0)                   # 0.7 xAG in un partido = élite

    base_score = 0.6 * key_pass_score + 0.4 * xAG_score

    # Contextual adjustment
    team_efficiency = stats.get("normalized_team_offensive_efficiency", 0.5)
    adjustment = 1 + (1 - team_efficiency) * 0.2      # en equipos con baja eficiencia, más mérito

    adjusted_score = base_score * adjustment
    final_score = min(max(adjusted_score, 0), 1.0)

    logger.info(f"Key Passes: {key_passes}, xAG: {xAG:.2f}, Team Eff.: {team_efficiency:.2f} "
                f"→ Final Score: {final_score:.4f}")

    return final_score


def calculate_distribution_score(stats: dict) -> float:
    """
    Measures variety, vision and range in distribution with special passes.

    Uses:
    - passes_switches
    - crosses_into_penalty_area
    - through_balls

    Auxiliary:
    - normalized_team_difficulty_index
    - match_pressure

    Returns:
    A float between 0 and 1.
    """
    logger.info("Calculating distribution score...")

    # Direct metrics
    switches = stats.get("passes_switches") or 0
    crosses = stats.get("crosses_into_penalty_area") or 0
    through_balls = stats.get("through_balls") or 0

    # Combined offensive intent
    total = switches + crosses + through_balls
    base_score = min(log1p(total) / log1p(10), 1.0)  # log scale, 10 = top

    # Context: high difficulty and pressure increase merit
    difficulty = stats.get("normalized_team_difficulty_index", 0.5)
    pressure = stats.get("match_pressure", 0.5)

    context_boost = 1 + 0.15 * (difficulty - 0.5) + 0.15 * (pressure - 0.5)
    adjusted_score = base_score * context_boost

    final_score = min(max(adjusted_score, 0), 1.0)

    logger.info(f"Switches: {switches}, Crosses: {crosses}, Through Balls: {through_balls}, "
                f"Difficulty: {difficulty:.2f}, Pressure: {pressure:.2f} "
                f"→ Final Score: {final_score:.4f}")

    return final_score



def calculate_playmaking(stats: dict, role: str) -> float:
    """
    Aggregates all playmaking components into a weighted score based on role.

    Submetrics:
    - Precision
    - Progression
    - Construction
    - Creativity
    - Distribution

    Role-specific weights are applied.
    """
    logger.info(f"Calculating playmaking score for role: {role}")

    weights = PLAYMAKING_WEIGHTS_BY_ROLE.get(role, DEFAULT_PLAYMAKING_WEIGHTS)

    precision = calculate_precision_score(stats)
    progression = calculate_progression_score(stats)
    construction = calculate_construction_score(stats)
    creativity = calculate_creativity_score(stats)
    distribution = calculate_distribution_score(stats)

    total_score = (
        weights["precision"] * precision +
        weights["progression"] * progression +
        weights["construction"] * construction +
        weights["creativity"] * creativity +
        weights["distribution"] * distribution
    )

    score = min(max(total_score, 0), 1.0)

    logger.info(f"Playmaking total = {score:.4f} "
                f"(Precision={precision:.2f}, Progression={progression:.2f}, "
                f"Construction={construction:.2f}, Creativity={creativity:.2f}, "
                f"Distribution={distribution:.2f})")

    return score
