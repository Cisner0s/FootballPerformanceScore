from field_player_rating_system.config.defensive_internal_weights import DEFENSIVE_WEIGHTS_BY_ROLE, \
    DEFAULT_DEFENSIVE_WEIGHTS
from field_player_rating_system.config.tackling_field_weights_by_role import (TACKLING_FIELD_WEIGHTS_BY_ROLE,
                                                                              DEFAULT_TACKLING_FIELD_WEIGHTS)
from field_player_rating_system.utils.log_config import setup_logger

logger = setup_logger('defensive_performance', 'defensive_performance.log')


def calculate_tackling(stats: dict, role: str) -> float:
    """
    Evaluates the tackling capacity considering success rate, volume, field sector importance,
    and contextual auxiliary metrics.

    Metrics used:
    - tackles
    - tackles_won
    - tackles_def_3rd
    - tackles_mid_3rd
    - tackles_att_3rd

    Auxiliary metrics used:
    - normalized_team_defensive_activity
    - normalized_team_difficulty_index
    - match_intensity

    Weights for different 3rds of the field:
    - config/tackling_field_weights_by_role.py
    """

    logger.info(f"--- Calculating Tackling Score for role: {role} ---")

    field_weights = TACKLING_FIELD_WEIGHTS_BY_ROLE.get(role, DEFAULT_TACKLING_FIELD_WEIGHTS)
    w_def = field_weights["defensive_3rd"]
    w_mid = field_weights["middle_3rd"]
    w_att = field_weights["attacking_3rd"]

    tackles_total = stats.get("tackles", 0)
    tackles_won = stats.get("tackles_won", 0)
    tackles_def_3rd = stats.get("tackles_def_3rd", 0)
    tackles_mid_3rd = stats.get("tackles_mid_3rd", 0)
    tackles_att_3rd = stats.get("tackles_att_3rd", 0)

    logger.info(f"Inputs - Total Tackles: {tackles_total}, Tackles Won: {tackles_won}, "
                f"Def 3rd: {tackles_def_3rd}, Mid 3rd: {tackles_mid_3rd}, Att 3rd: {tackles_att_3rd}")

    if tackles_total > 0:
        success_rate = tackles_won / tackles_total
    else:
        logger.warning("Tackles total is zero, applying fallback success rate = 0.35")
        success_rate = 0.375

    success_rate = min(max(success_rate, 0), 1)
    logger.info(f"Calculated Success Rate: {success_rate:.4f}")

    weighted_sector_score = (
        w_def * tackles_def_3rd +
        w_mid * tackles_mid_3rd +
        w_att * tackles_att_3rd
    )

    if tackles_total > 0:
        weighted_sector_score /= tackles_total
    else:
        weighted_sector_score = (w_def + w_mid + w_att) / 3

    weighted_sector_score = min(max(weighted_sector_score, 0.5), 1.0)
    logger.info(f"Weighted Sector Score: {weighted_sector_score:.4f}")

    volume_factor = min(tackles_won / 3, 2.0)
    logger.info(f"Volume Factor: {volume_factor:.4f}")

    # Base score composed of success, sector, and volume
    base_score = 0.6 * success_rate + 0.2 * weighted_sector_score + 0.2 * volume_factor
    logger.info(f"Base Score before context adjustment: {base_score:.4f}")

    team_def_activity = stats.get("normalized_team_defensive_activity", 0.5)
    team_difficulty = stats.get("normalized_team_difficulty_index", 0.5)
    match_intensity = stats.get("match_intensity", 1.0)

    context_factor = (team_def_activity + (1 - team_difficulty) + match_intensity) / 3
    context_factor = 1 + 0.2 * (context_factor - 1)
    context_factor = min(max(context_factor, 0.9), 1.1)

    logger.info(f"Context Factor after adjustment: {context_factor:.4f}")

    adjusted_score = base_score * context_factor
    final_score = min(max(adjusted_score, 0), 1)

    logger.info(f"✅ Final Tackling Score: {final_score:.4f}")

    return final_score


def calculate_interceptions(stats: dict, role: str) -> float:
    """
    Evaluates the player's defensive reading via interceptions.

    Metrics used:
    - interceptions

    Auxiliary metrics used:
    - normalized_defensive_reading
    - normalized_team_defensive_activity
    - normalized_team_difficulty_index
    - normalized_defensive_dependency
    """

    logger.info(f"--- Calculating Interceptions Score for role: {role} ---")

    interceptions = stats.get("interceptions", 0)

    logger.info(f"Inputs - Interceptions: {interceptions}")

    # Base score: simple proportion up to 10 interceptions
    base_score = min(interceptions / 6, 1)
    logger.info(f"Base Interceptions Score (normalized to max 10): {base_score:.4f}")

    # Contextual adjustment
    defensive_reading = stats.get("normalized_defensive_reading", 0.5)
    team_def_activity = stats.get("normalized_team_defensive_activity", 0.5)
    team_difficulty = stats.get("normalized_team_difficulty_index", 0.5)
    defensive_dependency = stats.get("normalized_defensive_dependency", 0.5)

    context_factor = (
        defensive_reading +
        team_def_activity +
        (1 - team_difficulty) +
        defensive_dependency
    ) / 4

    # Clamp context factor to a reasonable range
    context_factor = min(max(context_factor, 0.5), 1.5)

    logger.info(f"Auxiliary Metrics - Defensive Reading: {defensive_reading:.4f}, "
                f"Team Defensive Activity: {team_def_activity:.4f}, "
                f"Opponent Difficulty: {team_difficulty:.4f}, "
                f"Defensive Dependency: {defensive_dependency:.4f}")
    logger.info(f"Calculated Context Factor: {context_factor:.4f}")

    # Final interception score
    raw_score = base_score * context_factor
    final_score = min(max(raw_score, 0), 1)

    logger.info(f"✅ Final Interceptions Score: {final_score:.4f}")

    return final_score


def calculate_blocks(stats: dict, role: str) -> float:
    """
    Measures the player's capacity to block shots or passes, weighting shots more heavily.

    Metrics used:
    - blocked_shots
    - blocked_passes

    Auxiliary metrics used:
    - match_pressure
    - normalized_team_defensive_activity
    - normalized_avg_shots_conceded
    - normalized_defensive_dependency
    """

    logger.info(f"--- Calculating Blocks Score for role: {role} ---")

    blocked_shots = stats.get("blocked_shots", 0)
    blocked_passes = stats.get("blocked_passes", 0)

    logger.info(f"Inputs - Blocked Shots: {blocked_shots}, Blocked Passes: {blocked_passes}")

    # Base score: weighted blocks normalized to 5
    weighted_blocks = 1.5 * blocked_shots + 1.0 * blocked_passes
    base_score = min(weighted_blocks / 5, 1)
    logger.info(f"Weighted Blocks = 1.5*{blocked_shots} + 1.0*{blocked_passes} = {weighted_blocks:.2f}")
    logger.info(f"Base Blocks Score (normalized to 7): {base_score:.4f}")

    # Contextual adjustment
    match_pressure = stats.get("match_pressure", 1.0)
    team_def_activity = stats.get("normalized_team_defensive_activity", 0.5)
    avg_shots_conceded = stats.get("normalized_avg_shots_conceded", 0.5)
    defensive_dependency = stats.get("normalized_defensive_dependency", 0.5)

    context_factor = (
        match_pressure +
        team_def_activity +
        (1 - avg_shots_conceded) +
        defensive_dependency
    ) / 4

    context_factor = min(max(context_factor, 0.5), 1.5)

    logger.info(f"Auxiliary Metrics - Match Pressure: {match_pressure:.4f}, "
                f"Team Defensive Activity: {team_def_activity:.4f}, "
                f"Avg Shots Conceded (normalized): {avg_shots_conceded:.4f}, "
                f"Defensive Dependency: {defensive_dependency:.4f}")
    logger.info(f"Calculated Context Factor: {context_factor:.4f}")

    # Final block score
    raw_score = base_score * context_factor
    final_score = min(max(raw_score, 0), 1)

    logger.info(f"✅ Final Blocks Score: {final_score:.4f}")

    return final_score


def calculate_clearances(stats: dict, role: str) -> float:
    """
    Measures the player's effectiveness in making defensive clearances.

    Metrics used:
    - clearances

    Auxiliary metrics used:
    - normalized_team_defensive_activity
    - normalized_team_difficulty_index
    - match_intensity
    - team_defensive_activity
    """

    logger.info(f"--- Calculating Clearances Score for role: {role} ---")

    clearances = stats.get("clearances", 0)

    logger.info(f"Inputs - Total Clearances: {clearances}")

    # Base score: normalized to 8 clearances
    base_score = min(clearances / 8, 1)
    logger.info(f"Base Clearances Score (normalized to 10): {base_score:.4f}")

    # Contextual adjustment
    normalized_def_activity = stats.get("normalized_team_defensive_activity", 0.5)
    team_difficulty = stats.get("normalized_team_difficulty_index", 0.5)
    match_intensity = stats.get("match_intensity", 1.0)
    raw_def_activity = stats.get("team_defensive_activity", 0.5)

    context_factor = (
        normalized_def_activity +
        (1 - team_difficulty) +
        match_intensity +
        raw_def_activity
    ) / 4

    context_factor = min(max(context_factor, 0.5), 1.5)

    logger.info(f"Auxiliary Metrics - Normalized Team Defensive Activity: {normalized_def_activity:.4f}, "
                f"Team Defensive Activity (raw): {raw_def_activity:.4f}, "
                f"Opponent Difficulty: {team_difficulty:.4f}, "
                f"Match Intensity: {match_intensity:.4f}")
    logger.info(f"Calculated Context Factor: {context_factor:.4f}")

    # Final clearance score
    raw_score = base_score * context_factor
    final_score = min(max(raw_score, 0), 1)

    logger.info(f"✅ Final Clearances Score: {final_score:.4f}")

    return final_score


def calculate_aerial_duels(stats: dict, role: str) -> float:
    """
    Evaluates the player's success in aerial duels considering success rate and volume.

    Metrics used:
    - aerials_won
    - aerials_lost

    Auxiliary metrics used:
    - normalized_aerial_dominance
    - normalized_team_difficulty_index
    - match_intensity
    """

    logger.info(f"--- Calculating Aerial Duels Score for role: {role} ---")

    aerials_won = stats.get("aerials_won", 0)
    aerials_lost = stats.get("aerials_lost", 0)
    total_duels = aerials_won + aerials_lost

    logger.info(f"Inputs - Aerials Won: {aerials_won}, Aerials Lost: {aerials_lost}, Total Duels: {total_duels}")

    # Calculate success rate with fallback
    if total_duels > 0:
        success_rate = aerials_won / total_duels
    else:
        logger.warning("Total aerial duels is zero, applying fallback success rate = 0.5")
        success_rate = 0.5

    success_rate = min(max(success_rate, 0), 1)
    logger.info(f"Calculated Success Rate: {success_rate:.4f}")

    # Volume factor normalized to 8 duels
    volume_factor = min(total_duels / 8, 1)
    logger.info(f"Volume Factor (normalized to 10 duels): {volume_factor:.4f}")

    # Base score
    base_score = success_rate * volume_factor
    logger.info(f"Base Aerial Duels Score: {base_score:.4f}")

    # Contextual adjustment
    aerial_dominance = stats.get("normalized_aerial_dominance", 0.5)
    team_difficulty = stats.get("normalized_team_difficulty_index", 0.5)
    match_intensity = stats.get("match_intensity", 1.0)

    context_factor = (
        aerial_dominance +
        (1 - team_difficulty) +
        match_intensity
    ) / 3

    context_factor = min(max(context_factor, 0.5), 1.5)

    logger.info(f"Auxiliary Metrics - Aerial Dominance: {aerial_dominance:.4f}, "
                f"Opponent Difficulty: {team_difficulty:.4f}, "
                f"Match Intensity: {match_intensity:.4f}, ")
    logger.info(f"Calculated Context Factor: {context_factor:.4f}")

    # Final aerial duels score
    raw_score = base_score * context_factor
    final_score = min(max(raw_score, 0), 1)

    logger.info(f"✅ Final Aerial Duels Score: {final_score:.4f}")

    return final_score


def calculate_ground_duels(stats: dict, role: str) -> float:
    """
    Evaluates the player's success in ground duels considering success rate and volume.

    Metrics used:
    - challenges_won
    - challenges_lost

    Auxiliary metrics used:
    - normalized_team_defensive_activity
    - match_intensity
    - normalized_defensive_dependency
    """

    logger.info(f"--- Calculating Ground Duels Score for role: {role} ---")

    challenges_won = stats.get("challenges_won", 0)
    challenges_lost = stats.get("challenges_lost", 0)
    total_challenges = challenges_won + challenges_lost

    logger.info(f"Inputs - Challenges Won: {challenges_won}, Challenges Lost: {challenges_lost}, Total Challenges: {total_challenges}")

    # Calculate success rate with fallback
    if total_challenges > 0:
        success_rate = challenges_won / total_challenges
    else:
        logger.warning("Total ground duels is zero, applying fallback success rate = 0.3")
        success_rate = 0.3

    success_rate = min(max(success_rate, 0), 1)
    logger.info(f"Calculated Success Rate: {success_rate:.4f}")

    # Volume factor normalized to 7 duels
    volume_factor = min(total_challenges / 7, 1)
    logger.info(f"Volume Factor (normalized to 9 duels): {volume_factor:.4f}")

    # Base score
    base_score = success_rate * volume_factor
    logger.info(f"Base Ground Duels Score: {base_score:.4f}")

    # Contextual adjustment
    normalized_def_activity = stats.get("normalized_team_defensive_activity", 0.5)
    match_intensity = stats.get("match_intensity", 1.0)
    defensive_dependency = stats.get("normalized_defensive_dependency", 0.5)

    context_factor = (
        normalized_def_activity +
        match_intensity +
        defensive_dependency
    ) / 3

    context_factor = min(max(context_factor, 0.5), 1.5)

    logger.info(f"Auxiliary Metrics - Normalized Team Defensive Activity: {normalized_def_activity:.4f}, "
                f"Match Intensity: {match_intensity:.4f}, "
                f"Defensive Dependency: {defensive_dependency:.4f}")
    logger.info(f"Calculated Context Factor: {context_factor:.4f}")

    # Final ground duels score
    raw_score = base_score * context_factor
    final_score = min(max(raw_score, 0), 1)

    logger.info(f"✅ Final Ground Duels Score: {final_score:.4f}")

    return final_score


def calculate_defensive_performance(stats: dict, role: str) -> float:
    """
    Aggregates all defensive metrics into a single score, using role-specific internal weights.

    Components:
    - Tackling
    - Interceptions
    - Blocks
    - Clearances
    - Aerial Duels
    - Ground Duels
    """
    logger.info(f"--- Calculating Defensive Performance for role: {role} ---")

    weights = DEFENSIVE_WEIGHTS_BY_ROLE.get(role, DEFAULT_DEFENSIVE_WEIGHTS)

    tackling_score = calculate_tackling(stats, role)
    interception_score = calculate_interceptions(stats, role)
    block_score = calculate_blocks(stats, role)
    clearance_score = calculate_clearances(stats, role)
    aerial_score = calculate_aerial_duels(stats, role)
    ground_score = calculate_ground_duels(stats, role)

    logger.info(f"Tackling Score: {tackling_score:.4f} (Weight: {weights['tackling']:.2f})")
    logger.info(f"Interception Score: {interception_score:.4f} (Weight: {weights['interceptions']:.2f})")
    logger.info(f"Block Score: {block_score:.4f} (Weight: {weights['blocks']:.2f})")
    logger.info(f"Clearance Score: {clearance_score:.4f} (Weight: {weights['clearances']:.2f})")
    logger.info(f"Aerial Duels Score: {aerial_score:.4f} (Weight: {weights['aerial_duels']:.2f})")
    logger.info(f"Ground Duels Score: {ground_score:.4f} (Weight: {weights['ground_duels']:.2f})")

    total = (
        weights["tackling"] * tackling_score +
        weights["interceptions"] * interception_score +
        weights["blocks"] * block_score +
        weights["clearances"] * clearance_score +
        weights["aerial_duels"] * aerial_score +
        weights["ground_duels"] * ground_score
    )

    logger.info(f"✅ Final Defensive Performance Score: {total:.4f}")

    return total
