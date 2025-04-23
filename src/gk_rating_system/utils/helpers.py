import math

def normalize(value, max_value):
    """
    Normalize a value to the range [0, 1].

    Parameters:
    - value (float): The value to normalize.
    - max_value (float): The maximum possible value for normalization.

    Returns:
    - float: The normalized value in the range [0, 1].
    """
    if max_value > 0:
        return min(1, value / max_value)
    return 0


def logarithmic_scaling(value, max_value):
    """
    Apply logarithmic scaling to a value for normalization.

    Parameters:
    - value (float): The value to scale.
    - max_value (float): The maximum possible value for scaling.

    Returns:
    - float: The scaled value using logarithmic scaling.
    """
    if max_value > 0:
        return math.log(1 + value) / math.log(1 + max_value)
    return 0


def clamp(value, min_value, max_value):
    """
    Clamp a value to a specific range.

    Parameters:
    - value (float): The value to clamp.
    - min_value (float): The minimum allowed value.
    - max_value (float): The maximum allowed value.

    Returns:
    - float: The clamped value within the range [min_value, max_value].
    """
    return max(min_value, min(max_value, value))


def safe_percentage_score(value, weight=1.0, neutral_score=0.7):
    """
    Returns a safe score for a percentage value, handling None as a neutral case.

    Parameters:
    - value (float or None): The percentage value, expected in [0, 1] or [0, 100].
    - weight (float): Multiplier to scale the score.
    - neutral_score (float): Default score to use if value is None.

    Returns:
    - float: Weighted percentage score.
    """
    if value is None:
        return weight * neutral_score
    if value > 1:
        value /= 100.0  # Convert percentage to ratio if needed
    return weight * value

def clamp(value: float, min_value: float, max_value: float) -> float:
    """Clamp a value between min_value and max_value."""
    return max(min_value, min(value, max_value))