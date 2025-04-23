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
    logger.info("Starting calculation of goalkeeper score...")

    if not stats:
        logger.warning("No stats provided. Returning None.")
        return None, None

    # Define weights for each profile
    weights = {
        "goalkeeper": {
            "basic": 0.7,           # Basic performance
            "out_of_area": 0.05,    # Out-of-area actions
            "footwork": 0.05,        # Footwork
            "reliability": 0.2,    # Reliability
            "discipline": -0.2,     # Discipline (penalty)
            "offensive": 0.2        # Offensive participation (bonus)
        },
        "sweeper_keeper": {
            "basic": 0.7,           # Basic performance
            "out_of_area": 0.1,    # Out-of-area actions
            "footwork": 0.1,        # Footwork
            "reliability": 0.1,    # Reliability
            "discipline": -0.1,   # Discipline (penalty)
            "offensive": 0.25       # Offensive participation (bonus)
        }
    }
    logger.info(f"Selected profile: {profile}")

    # Select weights based on the profile
    w = weights[profile]

    # Helper function to log and validate scores
    def validate_and_log(metric_name, value):
        if value is None:
            logger.error(f"'{metric_name}' returned None. Check the corresponding calculation function.")
            return 0  # Default value to avoid breaking calculations
        logger.info(f"'{metric_name}' calculated: {value:.2f}")
        return value

    # Calculate individual metric scores
    try:
        scores = {
            "basic_performance": validate_and_log(
                "basic_performance", calculate_basic_performance(stats)
            ),
            "out_of_area_actions": validate_and_log(
                "out_of_area_actions", calculate_out_of_area_actions(stats)
            ),
            "footwork": validate_and_log(
                "footwork", calculate_footwork(stats)
            ),
            "reliability": validate_and_log(
                "reliability", calculate_reliability(stats)
            ),
            "discipline": validate_and_log(
                "discipline", calculate_discipline(stats)
            ),
            "offensive_participation": max(
                0, validate_and_log(
                    "offensive_participation", calculate_final_offensive_participation(stats)
                )
            )
        }

    except Exception as e:
        logger.error(f"Error calculating individual metric scores: {e}")
        return None, None

    logger.info("Individual metric scores calculated:")
    for metric, score in scores.items():
        logger.info(f"  - {metric}: {score:.2f}")

    # Calculate the final score
    # Sum all scores, tratando offensive participation como bonus (no penaliza)
    final_score = (
            w["basic"] * scores["basic_performance"] +
            w["out_of_area"] * scores["out_of_area_actions"] +
            w["footwork"] * scores["footwork"] +
            w["reliability"] * scores["reliability"] +
            w["discipline"] * (1 - scores["discipline"]) +
            w["offensive"] * scores["offensive_participation"]
    )

    # Apply sweeper_keeper bonus for risk
    if profile == "sweeper_keeper":
        final_score += 0.05
        logger.info(f"Applied sweeper_keeper bonus of 0.15 -> {final_score:.2f}")

    # Log the result
    logger.info(f"Final score calculation breakdown:")
    logger.info(
        f"  - Basic Performance: {w['basic']} * {scores['basic_performance']:.2f} = {w['basic'] * scores['basic_performance']:.2f}")
    logger.info(
        f"  - Out-of-Area Actions: {w['out_of_area']} * {scores['out_of_area_actions']:.2f} = {w['out_of_area'] * scores['out_of_area_actions']:.2f}")
    logger.info(f"  - Footwork: {w['footwork']} * {scores['footwork']:.2f} = {w['footwork'] * scores['footwork']:.2f}")
    logger.info(
        f"  - Reliability: {w['reliability']} * {scores['reliability']:.2f} = {w['reliability'] * scores['reliability']:.2f}")
    logger.info(
        f"  - Discipline: {w['discipline']} * {scores['discipline']:.2f} = {w['discipline'] * scores['discipline']:.2f}")
    logger.info(
        f"  - Offensive Participation: {w['offensive']} * {scores['offensive_participation']:.2f} = {w['offensive'] * scores['offensive_participation']:.2f}")
    logger.info(f"✅ Final Score: {final_score:.2f}")
    return final_score, scores
