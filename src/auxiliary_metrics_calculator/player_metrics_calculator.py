import numpy as np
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


def calculate_saving_performance(data):
    """Compute saving_performance metric with weighted adjustment for shots on target faced."""
    logger.info("Calculating saving_performance...")

    valid_data = data[data["psxG"] > 0].copy()
    invalid_data = data[data["psxG"] == 0].copy()

    valid_data["saving_performance"] = (
           (valid_data["psxG"] - valid_data["goals_against"]) /
           valid_data["shots_on_target_against"]
        ) * np.log(valid_data["shots_on_target_against"] + 1)

    """
    logger.info("Logging saving performance calculations...")
    valid_data.apply(
        lambda row: logger.info(
            f"Player ID -> {row['player_id']}, Match ID -> {row['match_id']}: ({row['psxG']} - {row['goals_against']}) / {row['shots_on_target_against']} * log({row['shots_on_target_against']} + 1) = {row['saving_performance']}"
        ),
        axis=1
    )
    """

    min_val = float(valid_data["saving_performance"].min())
    max_val = float(valid_data["saving_performance"].max())

    max_player_idx = valid_data["saving_performance"].idxmax()
    min_player_idx = valid_data["saving_performance"].idxmin()

    max_player_id = valid_data.loc[max_player_idx, "player_id"]
    min_player_id = valid_data.loc[min_player_idx, "player_id"]

    logger.info(f"Maximum saving_performance: {max_val}, player_id ID: {max_player_id}")
    logger.info(f"Minimum saving_performance: {min_val}, player_id ID: {min_player_id}")

    if min_val < 0:
        valid_data["saving_performance"] += abs(min_val)
        max_val += abs(min_val)
        min_val = 0.0

    logger.info(f"Maximum absolute value saving_performance: {max_val}, player_id ID: {max_player_id}")
    logger.info(f"Minimum absolute value saving_performance: {min_val}, player_id ID: {min_player_id}")

    if min_val == max_val:
        valid_data["normalized_saving_performance"] = 1.0
    else:
        valid_data["normalized_saving_performance"] = valid_data["saving_performance"].apply(
            lambda x: normalize(x, min_val, max_val)
        )

    invalid_data["saving_performance"] = None
    invalid_data["normalized_saving_performance"] = None
    invalid_data = invalid_data.dropna(axis=1, how="all")

    final_data = pd.concat([valid_data, invalid_data], ignore_index=True)
    logger.info("Finished calculating saving_performance.")
    return final_data[["player_id", "match_id", "saving_performance", "normalized_saving_performance"]]

def calculate_aerial_dominance(data):
    """Compute aerial_dominance metric and normalize values using min-max scaling with epsilon."""
    logger.info("Calculating aerial_dominance...")

    valid_data = data[data["aerial_duels_contested"] > 0].copy()
    invalid_data = data[data["aerial_duels_contested"] == 0].copy()

    valid_data["aerial_dominance"] = (valid_data["aerial_duels_won"] / valid_data["aerial_duels_contested"]
                                     ) * np.log(valid_data["aerial_duels_contested"] + 1)

    logger.info("Logging aerial dominance calculations...")
    valid_data.apply(
        lambda row: logger.info(
            f"Player ID -> {row['player_id']}, Match ID -> {row['match_id']}: ({row['aerial_duels_won']} / {row['aerial_duels_contested']}) * log({row['aerial_duels_contested']} + 1) = {row['aerial_dominance']}"
        ),
        axis=1
    )

    min_val = float(valid_data["aerial_dominance"].min())
    max_val = float(valid_data["aerial_dominance"].max())

    max_player_idx = valid_data["aerial_dominance"].idxmax()
    min_player_idx = valid_data["aerial_dominance"].idxmin()

    max_player_id = valid_data.loc[max_player_idx, "player_id"]
    min_player_id = valid_data.loc[min_player_idx, "player_id"]

    logger.info(f"Maximum aerial_dominance: {max_val}, player_id ID: {max_player_id}")
    logger.info(f"Minimum aerial_dominance: {min_val}, player_id ID: {min_player_id}")

    if min_val < 0:
        valid_data["aerial_dominance"] += abs(min_val)
        max_val += abs(min_val)
        min_val = 0.0

    valid_data["normalized_aerial_dominance"] = valid_data["aerial_dominance"].apply(
        lambda x: normalize(x, min_val, max_val)
    )

    invalid_data["aerial_dominance"] = None
    invalid_data["normalized_aerial_dominance"] = None
    invalid_data = invalid_data.dropna(axis=1, how="all")

    final_data = pd.concat([valid_data, invalid_data], ignore_index=True)
    logger.info("Finished calculating aerial_dominance.")
    return final_data[["player_id", "match_id", "aerial_dominance", "normalized_aerial_dominance"]]

def calculate_defensive_reading(data):
    """Compute defensive_reading metric and normalize values using log transformation."""
    logger.info("Calculating defensive_reading...")

    valid_data = data[data["minutes_played"] > 0].copy()
    invalid_data = data[data["minutes_played"] == 0].copy()

    valid_data["defensive_reading"] = (
        (valid_data["interceptions"] + 0.5 * valid_data["clearances"]) /
        valid_data["minutes_played"] * 90
    )

    valid_data["defensive_reading"] = np.log1p(valid_data["defensive_reading"])  # Apply log transformation to equilibrate de distribution
    """
    logger.info("Logging defensive reading calculations...")
    valid_data.apply(
        lambda row: logger.info(
            f"Player ID -> {row['player_id']}, Match ID -> {row['match_id']}: log(1 + ({row['interceptions']} + 0.5 * {row['clearances']}) / {row['minutes_played']} * 90) = {row['defensive_reading']}"
        ),
        axis=1
    )
    """
    min_val = float(valid_data["defensive_reading"].min())
    max_val = float(valid_data["defensive_reading"].max())

    max_player_idx = valid_data["defensive_reading"].idxmax()
    min_player_idx = valid_data["defensive_reading"].idxmin()

    max_player_id = valid_data.loc[max_player_idx, "player_id"]
    min_player_id = valid_data.loc[min_player_idx, "player_id"]

    logger.info(f"Maximum defensive_reading: {max_val}, player_id ID: {max_player_id}")
    logger.info(f"Minimum defensive_reading: {min_val}, player_id ID: {min_player_id}")

    valid_data["normalized_defensive_reading"] = valid_data["defensive_reading"].apply(
        lambda x: normalize(x, min_val, max_val)
    )

    invalid_data["defensive_reading"] = None
    invalid_data["normalized_defensive_reading"] = None
    invalid_data = invalid_data.dropna(axis=1, how="all")

    final_data = pd.concat([valid_data, invalid_data], ignore_index=True)
    logger.info("Finished calculating defensive_reading.")
    return final_data[["player_id", "match_id", "defensive_reading", "normalized_defensive_reading"]]

def calculate_final_third_activity(data):
    """Compute final_third_activity metric and normalize values using min-max scaling with epsilon."""
    logger.info("Calculating final_third_activity...")

    valid_data = data[data["touches"] > 0].copy()
    invalid_data = data[data["touches"] == 0].copy()

    valid_data["final_third_activity"] = ((valid_data["carries_into_final_third"] + valid_data[
                                            "touches_att_3rd"] +
                                            valid_data["progressive_carries"] + valid_data[
                                            "progressive_passes_received"]) /
                                            (valid_data["take_ons_attempted"] + valid_data["carries"] +
                                            valid_data["progressive_carries"] + valid_data[
                                            "progressive_passes_received"] +
                                            valid_data["touches"])
                                         )

    min_val = float(valid_data["final_third_activity"].min())
    max_val = float(valid_data["final_third_activity"].max())

    max_player_idx = valid_data["final_third_activity"].idxmax()
    min_player_idx = valid_data["final_third_activity"].idxmin()

    max_player_id = valid_data.loc[max_player_idx, "player_id"]
    min_player_id = valid_data.loc[min_player_idx, "player_id"]

    logger.info(f"Maximum final_third_activity: {max_val}, player_id ID: {max_player_id}")
    logger.info(f"Minimum final_third_activity: {min_val}, player_id ID: {min_player_id}")

    valid_data["normalized_final_third_activity"] = valid_data["final_third_activity"].apply(
        lambda x: normalize(x, min_val, max_val)
    )

    invalid_data["final_third_activity"] = None
    invalid_data["normalized_final_third_activity"] = None
    invalid_data = invalid_data.dropna(axis=1, how="all")

    final_data = pd.concat([valid_data, invalid_data], ignore_index=True)
    logger.info("Finished calculating final_third_activity.")
    return final_data[["player_id", "match_id", "final_third_activity", "normalized_final_third_activity"]]
