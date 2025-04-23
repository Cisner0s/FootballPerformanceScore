from gk_rating_system.utils.log_config import setup_logger
from gk_rating_system.utils.helpers import safe_percentage_score

# Configure logger for this module
logger = setup_logger('basic_performance', 'basic_performance.log')

def clamp(value: float, min_value: float, max_value: float) -> float:
    """Clamp a value between min_value and max_value."""
    return max(min_value, min(value, max_value))


def calculate_basic_performance(stats: dict) -> float:
    """
    Calculate the basic performance score of a goalkeeper based on normalized metrics.

    Parameters:
    - stats: A dictionary with the following normalized keys (0-1 or None for % metrics):
        - gk_goals_against
        - gk_save_pct (None, 0-1 or 0-100)
        - gk_psxg
        - gk_defensive_success (if None, computed from DI/DS)
        - team_offensive_efficiency
        - team_defensive_activity
        - avg_goals_conceded
        - match_intensity
        - saving_performance
        - gk_shots_on_target_against
        - gk_crosses
        - gk_crosses_stopped
        - challenges
        - blocked_shots
        - blocked_passes
        - interceptions
        - tackles_won

    Returns:
    - total_score: The total weighted performance score (float).
    """
    logger.info("Calculating basic performance score...")
    logger.info(f"Raw input stats: {stats}")

    # Helper to replace None with default
    def safe_value(key: str, default: float = 0.0) -> float:
        val = stats.get(key)
        return default if val is None else val

    # Sanitize and extract
    ga = safe_value("gk_goals_against")
    sp = safe_value("gk_save_pct")
    psxg = safe_value("gk_psxg")
    ds_rate = safe_value("gk_defensive_success")
    off_eff = safe_value("team_offensive_efficiency")
    def_act = safe_value("team_defensive_activity")
    avg_ga = safe_value("avg_goals_conceded")
    intensity = safe_value("match_intensity")
    save_perf = safe_value("saving_performance")
    shots_on_target = safe_value("gk_shots_on_target_against")

    # Normalize gk_save_pct
    if sp > 1:
        sp /= 100.0
    logger.info(
        f"Sanitized values: ga={ga}, sp={sp}, psxg={psxg}, off_eff={off_eff}, def_act={def_act}, avg_ga={avg_ga}, intensity={intensity}, save_perf={save_perf}, shots_on_target={shots_on_target}, ds_rate={ds_rate}")

    # 1. Goals Against
    raw_w_ga = 0.5 * (off_eff + def_act + avg_ga) / 3
    weight_ga = clamp(raw_w_ga, 0.1, 0.5)
    score_ga = (1.0 - ga) * weight_ga
    logger.info(f"GA weight={weight_ga:.4f}, score_ga=(1-ga)*w_ga => (1-{ga:.4f})*{weight_ga:.4f}={score_ga:.4f}")

    # 2. Save Percentage
    raw_w_sp = 0.65 * ((save_perf + off_eff) / 2 + (intensity + shots_on_target) / 2)
    weight_sp = clamp(raw_w_sp, 0.2, 0.8)
    score_sp = safe_percentage_score(sp, weight=weight_sp, neutral_score=save_perf)
    logger.info(f"SP weight={weight_sp:.4f}, score_sp=safe_percentage_score({sp:.4f}, {weight_sp:.4f})={score_sp:.4f}")

    # 3. PSxG Differential
    raw_w_ps = 0.55 * (off_eff + def_act) / 2
    weight_ps = clamp(raw_w_ps, 0.1, 0.6)
    score_ps = psxg * weight_ps
    logger.info(f"PSxG weight={weight_ps:.4f}, score_ps={psxg:.4f}*{weight_ps:.4f}={score_ps:.4f}")

    # 4. Defensive Success
    if ds_rate == 0.0:
        # fallback to DI/DS
        di = safe_value("gk_crosses") + safe_value("challenges") + safe_value("blocked_shots") + safe_value(
            "blocked_passes") + safe_value("interceptions")
        ds = safe_value("gk_crosses_stopped") + safe_value("tackles_won") + safe_value("blocked_shots") + safe_value(
            "blocked_passes") + safe_value("interceptions")
        if di == 0:
            logger.warning("DI is zero, setting defensive success rate to neutral 0.5")
            ds_rate = 0.5
        else:
            ds_rate = ds / di
        logger.info(f"Computed DS rate={ds}/{di}={ds_rate:.4f}")
    else:
        logger.info(f"Using provided DS rate={ds_rate:.4f}")
    weight_ds = 0.15
    score_ds = ds_rate * weight_ds
    logger.info(f"DS weight={weight_ds:.2f}, score_ds={ds_rate:.4f}*{weight_ds:.2f}={score_ds:.4f}")

    # Aggregate raw score
    raw_total_score = score_ga + score_sp + score_ps + score_ds
    logger.info(f"Raw Basic Performance Score={raw_total_score:.4f}")

    # Clamp to [-2, 2] to avoid outliers distorting the distribution
    clamped_score = clamp(raw_total_score, -2.0, 2.0)
    logger.info(f"Clamped Score = clamp({raw_total_score:.4f}, -2, 2) = {clamped_score:.4f}")

    # Normalize to [0, 1]
    normalized_score = (clamped_score + 2) / 4
    logger.info(f"Normalized Score = ({clamped_score:.4f} + 2) / 4 = {normalized_score:.4f}")

    return normalized_score
