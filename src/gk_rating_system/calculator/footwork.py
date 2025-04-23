import math

from gk_rating_system.utils.helpers import safe_percentage_score, clamp
from gk_rating_system.utils.log_config import setup_logger

# Configure logger for this module
logger = setup_logger('footwork', 'footwork.log')

def calculate_weighted_pass_accuracy(stats):
    """
    Calculate the weighted pass accuracy based on short, medium, and long passes.

    Parameters:
    - stats: A dictionary containing the following keys:
        - pass_completion_pct_short: Percentage of short passes completed (value between 0 and 100).
        - pass_completion_pct_medium: Percentage of medium passes completed (value between 0 and 100).
        - pass_completion_pct_long: Percentage of long passes completed (value between 0 and 100).

    Returns:
    - The normalized weighted pass accuracy score.
    """
    logger.info("Calculating weighted pass accuracy...")

    short_raw = stats.get("pass_completion_pct_short")
    medium_raw = stats.get("pass_completion_pct_medium")
    long_raw = stats.get("pass_completion_pct_long")

    short_pct = safe_percentage_score(short_raw, weight=1.0)
    medium_pct = safe_percentage_score(medium_raw, weight=1.0)
    long_pct = safe_percentage_score(long_raw, weight=1.0)

    logger.info(f"Short pass accuracy: safe_percentage_score({short_raw}, 1.0) = {short_pct:.4f}")
    logger.info(f"Medium pass accuracy: safe_percentage_score({medium_raw}, 1.0) = {medium_pct:.4f}")
    logger.info(f"Long pass accuracy: safe_percentage_score({long_raw}, 1.0) = {long_pct:.4f}")

    # Weights for short, medium, and long passes
    alpha_s, alpha_m, alpha_l = 1, 2, 3
    total_weight = alpha_s + alpha_m + alpha_l

    weighted_pass_accuracy = (
                                     alpha_s * short_pct +
                                     alpha_m * medium_pct +
                                     alpha_l * long_pct
                             ) / total_weight

    logger.info(f"Weighted Pass Accuracy = ("
                f"{alpha_s}*{short_pct:.4f} + {alpha_m}*{medium_pct:.4f} + {alpha_l}*{long_pct:.4f}) / {total_weight} "
                f"= {weighted_pass_accuracy:.4f}")

    return weighted_pass_accuracy


def calculate_offensive_progression(stats):
    """
    Calculate the offensive progression score based on progressive passes, passes into the final third,
    passes into the penalty area, and key passes.

    Parameters:
    - stats: A dictionary containing the following keys:
        - progressive_passes: Number of progressive passes made.
        - passes_into_final_third: Number of passes into the final third.
        - passes_into_penalty_area: Number of passes into the penalty area.
        - key_passes: Number of key passes made.
        - max_prog_factor: Historical maximum value of ProgFactor for normalization.

    Returns:
    - The normalized offensive progression score.
    """
    logger.info("Calculating offensive progression...")
    logger.info(f"Initial stats: Progressive Passes={stats['progressive_passes']}, "
                f"Passes into Final Third={stats['passes_into_final_third']}, "
                f"Passes into Penalty Area={stats['passes_into_penalty_area']}, "
                f"Key Passes={stats['key_passes']}")

    # Calculate ProgFactor
    prog_factor = (
            stats["progressive_passes"] +
            stats["passes_into_final_third"] +
            stats["passes_into_penalty_area"] +
            2 * stats["key_passes"]
    )
    logger.info(f"Calculated ProgFactor: {prog_factor}")

    # Normalize using logarithmic scaling
    max_prog_factor = 30 # Reference value or maximum expected scale for the number of offensive progression actions
    if max_prog_factor > 0:
        normalized_prog_factor = math.log(1 + prog_factor) / math.log(1 + max_prog_factor)
        logger.info(f"Normalized ProgFactor calculated: {normalized_prog_factor}")

    else:
        normalized_prog_factor = 0
        logger.info("max_prog_factor is zero or negative. Normalized ProgFactor set to 0.")

    return normalized_prog_factor


def calculate_pass_variety(stats):
    """
    Calculate the variety of passes made by the goalkeeper, including live passes, dead passes,
    free kicks, through balls, switches, crosses, throw-ins, and corner kicks.

    Parameters:
    - stats: A dictionary containing the following keys:
        - passes_live: Number of live passes.
        - passes_dead: Number of dead passes.
        - passes_free_kicks: Number of free kick passes.
        - through_balls: Number of through balls.
        - passes_switches: Number of switch passes.
        - crosses: Number of crosses.
        - throw_ins: Number of throw-ins.
        - corner_kicks_in: Number of corner kicks played inward.
        - corner_kicks_out: Number of corner kicks played outward.
        - corner_kicks_straight: Number of straight corner kicks.
        - max_variedad: Historical maximum value of Variedad for normalization.

    Returns:
    - The normalized pass variety score.
    """
    logger.info("Calculating pass variety...")
    logger.info(f"Stats: live={stats['passes_live']}, dead={stats['passes_dead']}, "
                f"free_kicks={stats['passes_free_kicks']}, through_balls={stats['through_balls']}, "
                f"switches={stats['passes_switches']}, crosses={stats['crosses']}, "
                f"throw_ins={stats['throw_ins']}, corners_in={stats['corner_kicks_in']}, "
                f"corners_out={stats['corner_kicks_out']}, corners_straight={stats['corner_kicks_straight']}")

    # Calculate variety score
    variety_score = (
            1.0 * stats["passes_live"] +
            0.5 * stats["passes_dead"] +
            0.7 * stats["passes_free_kicks"] +
            1.5 * stats["through_balls"] +
            1.2 * stats["passes_switches"] +
            1.0 * stats["crosses"] +
            0.3 * stats["throw_ins"] +
            0.6 * stats["corner_kicks_in"] +
            0.6 * stats["corner_kicks_out"] +
            0.6 * stats["corner_kicks_straight"]
    )
    logger.info(f"Raw Variety Score = {variety_score:.4f}")

    # Normalize using logarithmic scaling
    max_variedad = 35 # Represent the max variety contemplated
    if max_variedad > 0:
        normalized_variety = math.log(1 + variety_score) / math.log(1 + max_variedad)
        logger.info(f"Normalized Variety = log(1 + {variety_score:.4f}) / log(1 + {max_variedad}) = {normalized_variety:.4f}")

    else:
        normalized_variety = 0
        logger.info("max_variedad is zero or negative. Normalized Variety set to 0.")

    return normalized_variety


def calculate_goalkeeper_specific_stats(stats, beta=0.6):
    """
    Calculate goalkeeper-specific statistics, including launched pass effectiveness and average pass length.

    Parameters:
    - stats: A dictionary containing the following keys:
        - gk_passes_launched: Number of launched passes attempted.
        - gk_passes_completed_launched: Number of launched passes completed.
        - gk_goal_kick_length_avg: Average length of goal kicks.
        - min_gk_pass_length: Historical minimum pass length.
        - max_gk_pass_length: Historical maximum pass length.
    - beta: Weighting factor for launched pass effectiveness (default is 0.6).

    Returns:
    - The normalized goalkeeper-specific score.
    """
    logger.info("Calculating goalkeeper-specific statistics...")

    # 1. Launched pass effectiveness
    launched_total = stats.get("gk_passes_launched", 0) or 0
    launched_completed = stats.get("gk_passes_completed_launched", 0) or 0
    if launched_total > 0:
        launched_pass_effectiveness = launched_completed / launched_total
        logger.info(f"Launched pass effectiveness = {launched_completed} / {launched_total} = {launched_pass_effectiveness:.4f}")
    else:
        launched_pass_effectiveness = 0.0
        logger.info("No launched passes. Launched pass effectiveness = 0.0000")

    # 2. Logistic normalization of launched effectiveness
    k_logistic, x0_logistic = 8.0, 0.5
    normalized_launched_effectiveness = 1.0 / (1.0 + math.exp(-k_logistic * (launched_pass_effectiveness - x0_logistic)))
    logger.info(f"Logistic normalization of effectiveness = 1 / (1 + exp(-{k_logistic} * ({launched_pass_effectiveness:.4f} - {x0_logistic}))) = {normalized_launched_effectiveness:.4f}")

    # 3. Normalize average goal kick length with constants
    avg_length_raw = stats.get("gk_goal_kick_length_avg")
    # Fixed historical range
    min_length, max_length = 10.0, 50.0

    if avg_length_raw is None:
        normalized_avg_length = 0.5
        logger.warning("Average goal kick length is None; normalized_avg_length set to 0.5000.")
    else:
        # Ensure within bounds
        clamped_length = clamp(avg_length_raw, min_length, max_length)
        normalized_avg_length = (clamped_length - min_length) / (max_length - min_length)
        logger.info(
            f"Normalized avg goal kick length = ({clamped_length:.2f} - {min_length:.2f}) / ({max_length:.2f} - {min_length:.2f}) = {normalized_avg_length:.4f}")

    # 4. Final score combination
    goalkeeper_specific_score = beta * normalized_launched_effectiveness + (1.0 - beta) * normalized_avg_length
    logger.info(
        f"Goalkeeper-specific score = {beta:.2f} * {normalized_launched_effectiveness:.4f} + {(1.0 - beta):.2f} * {normalized_avg_length:.4f} = {goalkeeper_specific_score:.4f}")

    return goalkeeper_specific_score


def calculate_possession_control(stats):
    """
    Calculate the goalkeeper's possession control score based on touches in the defensive penalty area,
    live ball touches, successful dribbles, and progressive carries.

    Parameters:
    - stats: A dictionary containing the following keys:
        - touches_def_pen_area: Number of touches in the defensive penalty area.
        - touches_live_ball: Number of live ball touches.
        - take_ons_successful_pct: Percentage of successful dribbles (value between 0 and 1).
        - carries_progressive_distance: Total progressive carry distance.
        - max_touches_def_pen_area: Historical maximum touches in the defensive penalty area.
        - max_touches_live_ball: Historical maximum live ball touches.
        - max_carries_progressive_distance: Historical maximum progressive carry distance.

    Returns:
    - The normalized possession control score.
    """
    logger.info("Calculating possession control...")

    max_touches_def_pen_area = 30
    max_touches_live_ball = 50
    max_carries_progressive_distance = 200

    score = 0
    total_weight = 0

    # Touches in defensive penalty area
    touches_def_pen_area = stats.get("touches_def_pen_area")
    if touches_def_pen_area is not None:
        ratio = touches_def_pen_area / (max_touches_def_pen_area + 1)
        logger.info(
            f"Touch ratio in defensive area = {touches_def_pen_area} / {max_touches_def_pen_area + 1} = {ratio:.4f}")
        score += ratio * 0.3
        total_weight += 0.3

    # Live ball passes (en vez de touches_live_ball como decía la docstring)
    passes_live = stats.get("passes_live")
    if passes_live is not None:
        ratio = passes_live / (max_touches_live_ball + 1)
        logger.info(f"Live passes ratio = {passes_live} / {max_touches_live_ball + 1} = {ratio:.4f}")
        score += ratio * 0.2
        total_weight += 0.2

    # Progressive carry distance
    prog_distance = stats.get("carries_progressive_distance")
    if prog_distance is not None:
        ratio = prog_distance / (max_carries_progressive_distance + 1)
        logger.info(
            f"Progressive carry distance ratio = {prog_distance} / {max_carries_progressive_distance + 1} = {ratio:.4f}")
        score += ratio * 0.2
        total_weight += 0.2

    # Successful dribbles ratio
    take_ons_attempted = stats.get("take_ons_attempted")
    take_ons_successful = stats.get("take_ons_successful")
    if take_ons_attempted is not None and take_ons_attempted > 0 and take_ons_successful is not None:
        dribble_ratio = take_ons_successful / take_ons_attempted
        logger.info(f"Dribble success ratio = {take_ons_successful} / {take_ons_attempted} = {dribble_ratio:.4f}")
        score += dribble_ratio * 0.2
        total_weight += 0.2

    # Free kicks / dead passes
    passes_free_kicks = stats.get("passes_free_kicks")
    passes_dead = stats.get("passes_dead")
    if passes_free_kicks is not None and passes_dead is not None:
        free_kick_ratio = passes_free_kicks / (passes_dead + 1)
        logger.info(f"Free kick ratio = {passes_free_kicks} / ({passes_dead} + 1) = {free_kick_ratio:.4f}")
        score += free_kick_ratio * 0.1
        total_weight += 0.1

    if total_weight == 0:
        logger.info("No valid stats provided. Returning score = 0.0")
        return 0.0

    final_score = score / total_weight
    logger.info(f"Total weighted possession control score = {final_score:.4f}")
    return final_score


def calculate_footwork(stats, wprecision=0.4, wprog=0.3, wvariedad=0.1, wGK_specific=0.2, wposesion=0.1, beta=0.6):
    """
    Calculate the overall footwork score for a goalkeeper by combining multiple metrics:
    weighted pass accuracy, offensive progression, pass variety, goalkeeper-specific stats, and possession control.

    Parameters:
    - stats: A dictionary containing all necessary statistical data for the goalkeeper.
    - wprecision: Weight for weighted pass accuracy (default is 0.4).
    - wprog: Weight for offensive progression (default is 0.3).
    - wvariedad: Weight for pass variety (default is 0.1).
    - wGK_specific: Weight for goalkeeper-specific stats (default is 0.2).
    - wposesion: Weight for possession control (default is 0.1).
    - beta: Weighting factor for launched pass effectiveness in goalkeeper-specific stats (default is 0.6).

    Returns:
    - The final normalized footwork score.
    """
    logger.info("Calculating overall footwork score...")

    # Calculate individual metric scores
    precision_score = calculate_weighted_pass_accuracy(stats)
    logger.info(f"Precision Score (weighted pass accuracy) = {precision_score:.4f}")

    progression_score = calculate_offensive_progression(stats)
    logger.info(f"Progression Score (offensive progression) = {progression_score:.4f}")

    variety_score = calculate_pass_variety(stats)
    logger.info(f"Variety Score (pass variety) = {variety_score:.4f}")

    gk_specific_score = calculate_goalkeeper_specific_stats(stats, beta)
    logger.info(f"GK Specific Score = {gk_specific_score:.4f}")

    possession_score = calculate_possession_control(stats)
    logger.info(f"Possession Control Score = {possession_score:.4f}")

    # Apply weights to each metric
    weighted_precision = wprecision * precision_score
    weighted_progression = wprog * progression_score
    weighted_variety = wvariedad * variety_score
    weighted_gk_specific = wGK_specific * gk_specific_score
    weighted_possession = wposesion * possession_score

    logger.info(f"Weighted Scores: Precision={weighted_precision:.4f}, "
                f"Progression={weighted_progression:.4f}, Variety={weighted_variety:.4f}, "
                f"GK Specific={weighted_gk_specific:.4f}, Possession={weighted_possession:.4f}")

    # Calculate the final weighted score
    total_weights = wprecision + wprog + wvariedad + wGK_specific + wposesion
    final_score = (
                          weighted_precision + weighted_progression +
                          weighted_variety + weighted_gk_specific + weighted_possession
                  ) / total_weights

    logger.info(f"✅ Final Footwork Score = Total Weighted Score / Total Weights = {final_score:.4f}")

    # Apply consistency bonus if progression is 0 but other scores are strong
    if (
        progression_score == 0 and
        precision_score > 0.7 and
        variety_score > 0.85 and
        gk_specific_score > 0.15
    ):
        logger.info("Applying consistency bonus (5%) due to strong performance in all areas except progression.")
        final_score *= 1.05
        final_score = min(final_score, 1.0)

    return final_score
