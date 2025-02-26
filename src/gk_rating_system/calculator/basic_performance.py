from gk_rating_system.utils.log_config import setup_logger

# Configure logger for this module
logger = setup_logger('basic_performance', 'basic_performance.log')

def calculate_basic_performance(stats):
    """
    Calculate the basic performance score of a goalkeeper based on normalized metrics.

    Parameters:
    - stats: A dictionary with the following normalized keys:
        - gk_goals_against: Goals conceded (normalized between 0 and 1).
        - gk_save_pct: Save percentage (normalized between 0 and 1).
        - gk_psxg: PSxG differential (normalized between 0 and 1).
        - gk_defensive_success: Defensive success rate (normalized between 0 and 1).
        - team_offensive_efficiency: Offensive quality of the rival team (normalized between 0 and 1).
        - team_defensive_activity: Defensive activity of the goalkeeper's team (normalized between 0 and 1).
        - avg_goals_conceded: Average goals conceded per game (normalized between 0 and 1).
        - match_intensity: Match intensity (normalized between 0 and 1).
        - saving_performance: Quality of saves made (normalized between 0 and 1).
        - gk_shots_on_target_against: Shots on target faced (normalized between 0 and 1).
        - gk_crosses: Crosses attempted by the goalkeeper (normalized between 0 and 1).
        - gk_crosses_stopped: Crosses successfully stopped (normalized between 0 and 1).
        - challenges: Challenges attempted (normalized between 0 and 1).
        - blocked_shots: Shots blocked (normalized between 0 and 1).
        - blocked_passes: Passes blocked (normalized between 0 and 1).
        - interceptions: Interceptions made (normalized between 0 and 1).
        - tackles_won: Tackles won (normalized between 0 and 1).

    Returns:
    - total_score: The total weighted performance score.
    """
    weight_goals_against = 0.5 * (
            stats["team_offensive_efficiency"] + stats["team_defensive_activity"] + stats["avg_goals_conceded"]
    ) / 3
    score_goals_against = (1 - stats["gk_goals_against"]) * weight_goals_against

    weight_save_pct = 0.65 * (
            (stats["saving_performance"] + stats["team_offensive_efficiency"]) / 2 +
            (stats["match_intensity"] + stats["gk_shots_on_target_against"]) / 2
    )
    score_save_pct = stats["gk_save_pct"] * weight_save_pct

    weight_psxg = 0.55 * (stats["team_offensive_efficiency"] + stats["team_defensive_activity"]) / 2
    score_psxg = stats["gk_psxg"] * weight_psxg

    DI = (
            stats["gk_crosses"] + stats["challenges"] +
            stats["blocked_shots"] + stats["blocked_passes"] + stats["interceptions"]
    )
    DS = (
            stats["gk_crosses_stopped"] + stats["tackles_won"] +
            stats["blocked_shots"] + stats["blocked_passes"] + stats["interceptions"]
    )
    if DI > 0:
        ED = DS / DI  # Defensive Success Rate
    else:
        ED = 0  # No defensive involvement
    score_defensive_success = ED * 0.15  # Weight for defensive success

    total_score = score_goals_against + score_save_pct + score_psxg + score_defensive_success
    return total_score
