from field_player_rating_system.config.defensive_internal_weights import DEFENSIVE_WEIGHTS_BY_ROLE

weights = DEFENSIVE_WEIGHTS_BY_ROLE.get(role, DEFAULT_DEFENSIVE_WEIGHTS)


def calculate_tackling(stats: dict) -> float:
    """
    Evaluates the tackling capacity.

    Metrics used:
    - tackles
    - tackles_won

    Auxiliary metrics used:
    - normalized_team_defensive_activity
    - normalized_team_difficulty_index
    - match_intensity
    """
    ...


def calculate_interceptions(stats: dict) -> float:
    """
    Evaluates the player's defensive reading via interceptions.

    Metrics used:
    - interceptions

    Auxiliary metrics used:
    - normalized_defensive_reading
    - normalized_team_defensive_activity
    - normalized_team_difficulty_index
    """
    ...


def calculate_blocks(stats: dict) -> float:
    """
    Measures blocks of passes or shots.

    Metrics used:
    - blocked_passes
    - blocked_shots

    Auxiliary metrics used:
    - normalized_avg_shots_conceded
    - match_pressure
    - normalized_team_defensive_activity
    """
    ...


def calculate_clearances(stats: dict) -> float:
    """
    Measures successful clearances.

    Metrics used:
    - clearances

    Auxiliary metrics used:
    - normalized_team_defensive_activity
    - normalized_team_difficulty_index
    """
    ...


def calculate_aerial_duels(stats: dict) -> float:
    """
    Evaluates aerial duel performance.

    Metrics used:
    - aerial_duels_won
    - aerial_duels_total

    Auxiliary metrics used:
    - normalized_aerial_dominance
    - team_difficulty_index
    - match_intensity
    """
    ...


def calculate_ground_duels(stats: dict) -> float:
    """
    Evaluates success in ground duels.

    Metrics used:
    - challenges_won
    - challenges_total

    Auxiliary metrics used:
    - normalized_team_defensive_activity
    - normalized_defensive_dependency
    - normalized_team_difficulty_index
    """
    ...


def calculate_defensive_performance(stats: dict, role: str) -> float:
    """
    Aggregates all defensive metrics into a single score.

    Components:
    - Tackling
    - Interceptions
    - Blocks
    - Clearances
    - Aerial Duels
    - Ground Duels
    """
    tackling_score = calculate_tackling(stats)
    interception_score = calculate_interceptions(stats)
    block_score = calculate_blocks(stats)
    clearance_score = calculate_clearances(stats)
    aerial_score = calculate_aerial_duels(stats)
    ground_score = calculate_ground_duels(stats)

    total = (
        tackling_score +
        interception_score +
        block_score +
        clearance_score +
        aerial_score +
        ground_score
    ) / 6

    return total
