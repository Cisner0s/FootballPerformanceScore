from gk_rating_system.utils.log_config import setup_logger

# Configure logger for this module
logger = setup_logger('out_of_area_actions', 'out_of_area_actions.log')

def calculate_out_of_area_actions(stats, wbase=0.45):
    """
    Calculates the weighted score for defensive actions outside the penalty area.

    Parameters:
    - stats: A dictionary with the following normalized keys:
        - gk_def_actions_outside_pen_area: Number of defensive actions outside the penalty area (normalized between 0 and 1).
        - gk_avg_distance_def_actions: Average distance from goal where defensive actions occur (normalized between 0 and 1).
        - rival_team_difficulty_index: Difficulty index of the opposing team (normalized between 0 and 1).
    - wbase: Base weighting factor (between 0.4 and 0.5).

    Returns:
    - The weighted score for defensive actions outside the penalty area.
    """
    weight = wbase * (
        stats["gk_avg_distance_def_actions"] + stats["rival_team_difficulty_index"]
    ) / 2

    score = weight * (
        stats["gk_def_actions_outside_pen_area"] + stats["gk_avg_distance_def_actions"]
    ) / 2

    return score