import pandas as pd
from auxiliary_metrics_calculator.database_connection import logger, get_db_cursor
from auxiliary_metrics_calculator.utils.log_config import setup_logger

# Configure logger for player metrics
logger = setup_logger('player_metrics_calculator', 'player_metrics_calculator.log')


def normalize(value, min_val, max_val):
    if max_val > min_val:
        epsilon = 0.1  # Evitar valores extremos de 0 y 1
        normalized_value = (float(value) - min_val) / (max_val - min_val)
        return epsilon + (1 - 2 * epsilon) * normalized_value
    else:
        return 0.5

def calculate_offensive_dependency(data):
    """Compute offensive_dependency metric and normalize values using min-max scaling with epsilon."""
    logger.info("Calculating offensive_dependency...")

    # Apply coefficients to key offensive actions
    data["weighted_player_key_actions"] = (
            data["player_take_ons_successful"].astype(float) * 0.5 +
            data["player_progressive_carries"].astype(float) * 0.5 +
            data["player_progressive_passes"].astype(float) * 0.7 +
            data["player_shot_creating_actions"].astype(float) * 1.2 +
            data["player_goal_creating_actions"].astype(float) * 1.5 +
            data["player_assists"].astype(float) * 1.7 +
            data["player_goals"].astype(float) * 2
    )

    data["weighted_team_key_actions"] = (
            data["team_take_ons_successful"].astype(float) * 0.5 +
            data["team_progressive_carries"].astype(float) * 0.5 +
            data["team_progressive_passes"].astype(float) * 0.7 +
            data["team_shot_creating_actions"].astype(float) * 1.2 +
            data["team_goal_creating_actions"].astype(float) * 1.5 +
            data["team_assists"].astype(float) * 1.7 +
            data["team_goals"].astype(float) * 2
    )

    # Split data into valid and invalid sets
    valid_data = data[data["weighted_team_key_actions"] > 0].copy()
    invalid_data = data[data["weighted_team_key_actions"] == 0].copy()

    # Compute offensive dependency
    valid_data["offensive_dependency"] = valid_data["weighted_player_key_actions"] / valid_data[
        "weighted_team_key_actions"]

    """
    logger.info("Logging offensive dependency calculations...")
    valid_data.apply(
        lambda row: logger.info(
            f"Player ID -> {row['player_id']}, Match ID -> {row['match_id']}: {row['weighted_player_key_actions']} / {row['weighted_team_key_actions']} = {row['offensive_dependency']}"
        ),
        axis=1
    )
    """

    min_val = float(valid_data["offensive_dependency"].min())
    max_val = float(valid_data["offensive_dependency"].max())

    # Encontrar los índices de los equipos con el máximo y mínimo
    max_player_idx = valid_data["offensive_dependency"].idxmax()
    min_player_idx = valid_data["offensive_dependency"].idxmin()

    # Obtener los team_id correspondientes
    max_player_id = valid_data.loc[max_player_idx, "player_id"]
    min_player_id = valid_data.loc[min_player_idx, "player_id"]

    # Log para mostrar el máximo, mínimo y sus team_id
    logger.info(f"Maximum {"offensive_dependency"}: {max_val}, player_id ID: {max_player_id}")
    logger.info(f"Minimum {"offensive_dependency"}: {min_val}, player_id ID: {min_player_id}")

    valid_data["normalized_offensive_dependency"] = valid_data["offensive_dependency"].apply(
        lambda x: normalize(x, min_val, max_val)
    )

    # Assign NULL values for invalid data
    invalid_data["offensive_dependency"] = None
    invalid_data["normalized_offensive_dependency"] = None
    invalid_data = invalid_data.dropna(axis=1, how="all")

    # Concatenate results
    final_data = pd.concat([valid_data, invalid_data], ignore_index=True)
    logger.info("Finished calculating offensive_dependency.")
    return final_data[["player_id", "match_id", "offensive_dependency", "normalized_offensive_dependency"]]

def calculate_defensive_dependency(data):
    """Compute defensive_dependency metric and normalize values using min-max scaling with epsilon."""
    logger.info("Calculating defensive_dependency...")

    # Apply coefficients to key defensive actions
    data["weighted_player_defensive_actions"] = (
        data["player_tackles"].astype(float) * 0.9 +
        data["player_blocks"].astype(float) * 1.0 +
        data["player_interceptions"].astype(float) * 1.2 +
        data["player_clearances"].astype(float) * 1.0 +
        data["player_challenge_won"].astype(float) * 1.1
    )

    data["weighted_team_defensive_actions"] = (
        data["team_tackles"].astype(float) * 0.9 +
        data["team_blocks"].astype(float) * 1.0 +
        data["team_interceptions"].astype(float) * 1.2 +
        data["team_clearances"].astype(float) * 1.0 +
        data["team_challenge_won"].astype(float) * 1.1
    )

    # Split data into valid and invalid sets
    valid_data = data[data["weighted_team_defensive_actions"] > 0].copy()
    invalid_data = data[data["weighted_team_defensive_actions"] == 0].copy()

    # Compute defensive dependency
    valid_data["defensive_dependency"] = valid_data["weighted_player_defensive_actions"] / valid_data["weighted_team_defensive_actions"]

    """
    logger.info("Logging defensive dependency calculations...")
    valid_data.apply(
        lambda row: logger.info(
            f"Player ID -> {row['player_id']}, Match ID -> {row['match_id']}: {row['weighted_player_defensive_actions']} / {row['weighted_team_defensive_actions']} = {row['defensive_dependency']}"
        ),
        axis=1
    )
    """

    min_val = float(valid_data["defensive_dependency"].min())
    max_val = float(valid_data["defensive_dependency"].max())

    max_player_idx = valid_data["defensive_dependency"].idxmax()
    min_player_idx = valid_data["defensive_dependency"].idxmin()

    max_player_id = valid_data.loc[max_player_idx, "player_id"]
    min_player_id = valid_data.loc[min_player_idx, "player_id"]

    logger.info(f"Maximum defensive_dependency: {max_val}, player_id ID: {max_player_id}")
    logger.info(f"Minimum defensive_dependency: {min_val}, player_id ID: {min_player_id}")

    valid_data["normalized_defensive_dependency"] = valid_data["defensive_dependency"].apply(
        lambda x: normalize(x, min_val, max_val)
    )

    # Assign NULL values for invalid data
    invalid_data["defensive_dependency"] = None
    invalid_data["normalized_defensive_dependency"] = None
    invalid_data = invalid_data.dropna(axis=1, how="all")

    # Concatenate results
    final_data = pd.concat([valid_data, invalid_data], ignore_index=True)
    logger.info("Finished calculating defensive_dependency.")
    return final_data[["player_id", "match_id", "defensive_dependency", "normalized_defensive_dependency"]]

def calculate_combined_dependency(data, alpha=0.5, beta=0.5):
    """Compute combined_dependency metric as a weighted combination of offensive and defensive dependency."""
    logger.info("Calculating combined_dependency...")

    valid_data = data[(data["normalized_offensive_dependency"].notnull()) & (data["normalized_defensive_dependency"].notnull())].copy()
    invalid_data = data[(data["normalized_offensive_dependency"].isnull()) | (data["normalized_defensive_dependency"].isnull())].copy()

    valid_data["combined_dependency"] = (
        valid_data["normalized_offensive_dependency"].astype(float) * alpha +
        valid_data["normalized_defensive_dependency"].astype(float) * beta
    )

    """
    logger.info("Logging combined dependency calculations...")
    valid_data.apply(
        lambda row: logger.info(
            f"Player ID -> {row['player_id']}, Match ID -> {row['match_id']}: {row['normalized_offensive_dependency']} * {alpha} + {row['normalized_defensive_dependency']} * {beta} = {row['combined_dependency']}"
        ),
        axis=1
    )
    """

    min_val = float(valid_data["combined_dependency"].min())
    max_val = float(valid_data["combined_dependency"].max())

    max_player_idx = valid_data["combined_dependency"].idxmax()
    min_player_idx = valid_data["combined_dependency"].idxmin()

    max_player_id = valid_data.loc[max_player_idx, "player_id"]
    min_player_id = valid_data.loc[min_player_idx, "player_id"]

    logger.info(f"Maximum combined_dependency: {max_val}, player_id ID: {max_player_id}")
    logger.info(f"Minimum combined_dependency: {min_val}, player_id ID: {min_player_id}")

    valid_data["normalized_combined_dependency"] = valid_data["combined_dependency"].apply(
        lambda x: normalize(x, min_val, max_val)
    )

    # Assign NULL values for invalid data
    invalid_data["combined_dependency"] = None
    invalid_data["normalized_combined_dependency"] = None
    invalid_data = invalid_data.dropna(axis=1, how="all")

    # Concatenate results
    final_data = pd.concat([valid_data, invalid_data], ignore_index=True)
    logger.info("Finished calculating combined_dependency.")
    return final_data[["player_id", "match_id", "combined_dependency", "normalized_combined_dependency"]]