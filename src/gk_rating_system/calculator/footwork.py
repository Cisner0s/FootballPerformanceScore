import math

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
    # Normalize percentages to [0, 1]
    pass_completion_pct_short = stats["pass_completion_pct_short"] / 100
    pass_completion_pct_medium = stats["pass_completion_pct_medium"] / 100
    pass_completion_pct_long = stats["pass_completion_pct_long"] / 100

    # Weights for short, medium, and long passes
    alpha_s, alpha_m, alpha_l = 1, 2, 3
    total_weight = alpha_s + alpha_m + alpha_l

    # Weighted pass accuracy calculation
    weighted_pass_accuracy = (
                                     (alpha_s * pass_completion_pct_short) +
                                     (alpha_m * pass_completion_pct_medium) +
                                     (alpha_l * pass_completion_pct_long)
                             ) / total_weight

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
    # Calculate ProgFactor
    prog_factor = (
            stats["progressive_passes"] +
            stats["passes_into_final_third"] +
            stats["passes_into_penalty_area"] +
            2 * stats["key_passes"]
    )

    # Normalize using logarithmic scaling
    max_prog_factor = stats["max_prog_factor"]
    if max_prog_factor > 0:
        normalized_prog_factor = math.log(1 + prog_factor) / math.log(1 + max_prog_factor)
    else:
        normalized_prog_factor = 0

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

    # Normalize using logarithmic scaling
    max_variedad = stats["max_variedad"]
    if max_variedad > 0:
        normalized_variety = math.log(1 + variety_score) / math.log(1 + max_variedad)
    else:
        normalized_variety = 0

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
    # Calculate launched pass effectiveness
    if stats["gk_passes_launched"] > 0:
        launched_pass_effectiveness = stats["gk_passes_completed_launched"] / stats["gk_passes_launched"]
    else:
        launched_pass_effectiveness = 0

    # Logistic normalization for launched pass effectiveness
    k_logistic, x0_logistic = 10, 0.5
    normalized_launched_effectiveness = 1 / (1 + math.exp(-k_logistic * (launched_pass_effectiveness - x0_logistic)))

    # Normalize average pass length
    avg_pass_length = stats["gk_goal_kick_length_avg"]
    min_length, max_length = stats["min_gk_pass_length"], stats["max_gk_pass_length"]
    if max_length > min_length:
        normalized_avg_length = (avg_pass_length - min_length) / (max_length - min_length)
    else:
        normalized_avg_length = 0

    # Combine scores with weighting
    goalkeeper_specific_score = beta * normalized_launched_effectiveness + (1 - beta) * normalized_avg_length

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
    # Normalize touches in the defensive penalty area
    if stats["max_touches_def_pen_area"] > 0:
        normalized_def_pen_touches = stats["touches_def_pen_area"] / stats["max_touches_def_pen_area"]
    else:
        normalized_def_pen_touches = 0

    # Normalize live ball touches
    if stats["max_touches_live_ball"] > 0:
        normalized_live_ball_touches = stats["touches_live_ball"] / stats["max_touches_live_ball"]
    else:
        normalized_live_ball_touches = 0

    # Successful dribbles are already normalized
    normalized_dribbles = stats["take_ons_successful_pct"]

    # Normalize progressive carry distance
    if stats["max_carries_progressive_distance"] > 0:
        normalized_carry_distance = stats["carries_progressive_distance"] / stats["max_carries_progressive_distance"]
    else:
        normalized_carry_distance = 0

    # Aggregate scores with weights
    omega1, omega2, omega3, omega4 = 0.4, 0.2, 0.2, 0.2
    total_weight = omega1 + omega2 + omega3 + omega4
    possession_control_score = (
                                       omega1 * normalized_def_pen_touches +
                                       omega2 * normalized_live_ball_touches +
                                       omega3 * normalized_dribbles +
                                       omega4 * normalized_carry_distance
                               ) / total_weight

    return possession_control_score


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
    # Calculate individual metric scores
    precision_score = calculate_weighted_pass_accuracy(stats)
    progression_score = calculate_offensive_progression(stats)
    variety_score = calculate_pass_variety(stats)
    gk_specific_score = calculate_goalkeeper_specific_stats(stats, beta)
    possession_score = calculate_possession_control(stats)

    # Apply weights to each metric
    weighted_precision = wprecision * precision_score
    weighted_progression = wprog * progression_score
    weighted_variety = wvariedad * variety_score
    weighted_gk_specific = wGK_specific * gk_specific_score
    weighted_possession = wposesion * possession_score

    # Calculate the final weighted score
    total_weights = wprecision + wprog + wvariedad + wGK_specific + wposesion
    final_score = (
                          weighted_precision + weighted_progression + weighted_variety + weighted_gk_specific + weighted_possession
                  ) / total_weights

    return final_score
