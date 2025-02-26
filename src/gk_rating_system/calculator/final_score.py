from gk_rating_system.calculator.basic_performance import calculate_basic_performance
from gk_rating_system.calculator.discipline import calculate_discipline
from gk_rating_system.calculator.footwork import calculate_footwork
from gk_rating_system.calculator.offensive_participation import calculate_final_offensive_participation
from gk_rating_system.calculator.out_of_area_actions import calculate_out_of_area_actions
from gk_rating_system.calculator.reliability import calculate_reliability
from gk_rating_system.utils.log_config import setup_logger

# Configure logger for this module
logger = setup_logger('final_score', 'final_score.log')



def calculate_goalkeeper_score(stats, profile="goalkeeper"):
    """
    Calculate the overall score for a goalkeeper based on their performance metrics.
    The participation offensive is treated as a bonus that only adds to the final score.

    Parameters:
    - stats: A dictionary containing all necessary statistical data for the goalkeeper.
    - profile: The goalkeeper's playing style profile ("goalkeeper" or "sweeper_keeper").

    Returns:
    - final_score: The overall score for the goalkeeper (float).
    - scores: A dictionary containing individual metric scores.
    """
    if not stats:
        return None, None

    # Define weights for each profile
    weights = {
        "goalkeeper": {
            "basic": 0.6,           # Basic performance
            "out_of_area": 0.05,    # Out-of-area actions
            "footwork": 0.1,        # Footwork
            "reliability": 0.25,    # Reliability
            "discipline": -0.2,     # Discipline (penalty)
            "offensive": 0.2        # Offensive participation (bonus)
        },
        "sweeper_keeper": {
            "basic": 0.4,           # Basic performance
            "out_of_area": 0.15,    # Out-of-area actions
            "footwork": 0.3,        # Footwork
            "reliability": 0.15,    # Reliability
            "discipline": -0.15,   # Discipline (penalty)
            "offensive": 0.25       # Offensive participation (bonus)
        }
    }

    # Select weights based on the profile
    w = weights[profile]

    # Calculate individual metric scores
    scores = {
        "basic_performance": calculate_basic_performance(stats),
        "out_of_area_actions": calculate_out_of_area_actions(stats, w["out_of_area"]),
        "footwork": calculate_footwork(stats, w["footwork"]),
        "reliability": calculate_reliability(stats, w["reliability"]),
        "discipline": calculate_discipline(stats, w["discipline"]),
        "offensive_participation": max(0, calculate_final_offensive_participation(stats, w["offensive"]))
        # Ensure offensive participation does not subtract points
    }

    # Calculate the final score
    # Sum all scores, treating offensive participation as a bonus
    final_score = (
        scores["basic_performance"] +
        scores["out_of_area_actions"] +
        scores["footwork"] +
        scores["reliability"] +
        scores["discipline"] +
        scores["offensive_participation"]
    )

    # Log the result
    logger.info(f"✅ Calculated {profile} rating: {final_score:.2f}")
    return final_score, scores
