def get_weights(profile="goalkeeper"):
    """
    Get the weights for a specific goalkeeper profile.

    Parameters:
    - profile (str): The goalkeeper's playing style profile. Options are "goalkeeper" or "sweeper_keeper".

    Returns:
    - dict: A dictionary containing the weights for each metric.
    """
    # Define weights for each profile
    weights = {
        "goalkeeper": {
            "basic": 0.6,           # Basic performance
            "out_of_area": 0.05,    # Out-of-area actions
            "footwork": 0.1,        # Footwork
            "reliability": 0.25,    # Reliability
            "discipline": -0.1,     # Discipline
            "offensive": 0.2        # Offensive participation (bonus)
        },
        "sweeper_keeper": {
            "basic": 0.4,           # Basic performance
            "out_of_area": 0.15,    # Out-of-area actions
            "footwork": 0.3,        # Footwork
            "reliability": 0.15,    # Reliability
            "discipline": -0.075,   # Discipline
            "offensive": 0.25       # Offensive participation (bonus)
        }
    }

    # Return the weights for the specified profile
    return weights.get(profile, {})